"""Render a private, offline reading report. Python 3.9+, standard library."""
import base64
import html
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

def h(value):
    return html.escape(str(value)).replace('\n', '<br>')

def title(label, heading):
    return f'<div class="label">{h(label)}</div><h2>{h(heading)}</h2>'

def paragraphs(lines):
    tags = {'> ':'blockquote', '* ':'b', '~ ':'small'}
    result = []
    for line in lines:
        tag = tags.get(line[:2])
        if tag:
            line = line[2:]
        text = f'<{tag}>{h(line)}</{tag}>' if tag else h(line)
        result.append(text if tag == 'blockquote' else f'<p>{text}</p>')
    return ''.join(result)

def image(book, root):
    if not book.get('cover'):
        return ''
    path = root / book['cover']
    kind = {'.jpg':'jpeg','.jpeg':'jpeg','.png':'png','.webp':'webp'}[path.suffix.lower()]
    blob = base64.b64encode(path.read_bytes()).decode()
    return f'<img alt="" src="data:image/{kind};base64,{blob}">'

def build(d, root):
    pages = []
    def add(name, color, body, cls='', **meta):
        pages.append([h(name),color,body,dict(cls=cls,**meta)])
    year = d['year']
    period = d['period']
    label = d.get('name','') or '我的'
    header = label+' · 阅读轨迹'
    cover=dict(year=str(year),title=d.get('title','年度阅读报告'),
               subtitle=d['name']+'的阅读轨迹' if d.get('name') else '我的阅读轨迹',
               action='翻开这一年　↑' if d.get('title','年度阅读报告')=='年度阅读报告' else '翻开书页　↑')
    add('封面',0,f'<div class="label">{h(header)}</div><div class="year">{h(year)}</div>'
        f'<h1>{h(d.get("title","年度阅读报告"))}</h1><button class="control" data-go="1">翻开书页　↑</button>','center',theme='cover')
    def count(n):
        if type(n) is not int or n<0:
            raise ValueError('Expected nonnegative integer count')
        return f'<span class="num" data-n="{n}">{n}</span>'
    if d.get('meeting'):
        m = d['meeting']
        add('与书相伴',1,title(m['label'],m['title'])+'<div>已经过去了 '+count(m['days'])+' 天</div>'+paragraphs([m['text']]),'center',theme='meeting')
    if d.get('stats') or 'days' in d:
        if 'days' in d and not d.get('statsTitle'):
            body = f'<div class="label">{h(period)}</div><h2>你读了 {count(d["days"])} 天</h2>'
        else:
            body = title(period,d.get('statsTitle') or '这段时间的阅读记录')
            if 'days' in d:
                body+='<p>你有 '+count(d['days'])+' 天在读书</p>'
        add('阅读时光',2,body+paragraphs(d.get('stats',[])),'center',theme='days')
    months=d.get('months',[])
    if months:
        peak=max(1,max(m[1] for m in months))
        days=max(m[2] for m in months)
        items=''
        for name,t,n in months:
            items+=f'<div><span>{h(name)}</span><i style="width:{100*t/peak}%;opacity:{1 if t==peak else .45}"></i><span>{t//60} 时 {t%60:02d} 分</span><span style="font-weight:{700 if n==days else 400}">{int(n)} 天</span></div>'
        longest = [m[0] for m in months if m[1] == peak]
        most_days = [m[0] for m in months if m[2] == days]
        heading = '各月阅读时长和天数'
        if len(months)>1 and len(longest)==len(most_days)==1 and days>0:
            heading = (f'{longest[0]}读得最久，阅读天数也最多' if longest==most_days
                       else f'{longest[0]}读得最久，{most_days[0]}读得最勤')
        add('阅读日历',4,title(period,d.get('monthTitle') or heading)+'<div class="months">'+items+'</div>',theme='months')
    books=sorted(d.get('books',[]),key=lambda x:x['minutes'],reverse=True)[:10]
    if books:
        items=''
        for b in books:
            t=int(b['minutes'])
            items+=f'<div>{image(b,root)}<span>{h(b["title"])}<small>{t//60} 小时 {t%60} 分</small></span></div>'
        heading = '按阅读时长排列的书目'
        if len(books)>1 and books[0]['minutes']>books[1]['minutes']:
            heading = f'你读得最久的是《{books[0]["title"]}》'
        add('阅读时长',1,title(period,d.get('booksTitle') or heading)+'<div class="shelf">'+items+'</div>',theme='books')
    num=0
    def section(name):
        nonlocal num
        num+=1
        return f'{num:02d}　{name}'
    def story(key,name,color,cls=''):
        item=d.get(key)
        if item:
            label = item.get('label') or name
            if key == 'connection' and label in ('跨书阅读', '跨书关联', '两处记录放在一起读'):
                label = name
            lab=section(label)
            add(lab,color,title(lab,item['title'])+paragraphs(item['body']),cls,theme={'reading':'habits','connection':'shared','change':'revision','tension':'contrast'}[key])
    story('reading','这一年，你是怎样阅读的？',3)
    # Older inputs may have mixed inferred questions into reading evidence.
    lines=[]
    followups=list(d.get('followups',[]))
    for original in d.get('threads',[]):
        steps=[]
        for step in original['steps']:
            if step.get('open'):
                followups.append(step['question'])
            else:
                steps.append(step)
        if steps:
            lines.append(dict(original,steps=steps))
    if len(lines) > 3:
        raise ValueError('主线最多 3 条，请按阅读证据筛选后重新生成。')
    if lines:
        lab=section('你想弄明白什么？')
        overview='<h2 class="pause">'+h(d.get('overview','一次次翻开这些书，\n你想弄明白什么？'))+'</h2>'
        for line in lines:
            overview+=f'<div class="wonder"><div class="label">{h(line["label"])}</div>{h(line["question"])}</div>'
        add(lab,4,overview,'center',theme='questions')
    for group,line in enumerate(lines):
        steps=line['steps']
        if not 1<=len(steps)<=5:
            raise ValueError('Each thread needs 1–5 steps')
        color=[4,2,3][group%3]
        lab=f'{num:02d}　'+line['label']
        if len(steps)>1:
            body=title(lab,line['question'])+paragraphs([line['lead']])
            for j,step in enumerate(steps):
                delay=.12+1.42*j/(len(steps)-1)
                body+=f'<div class="stop"><div style="--delay:{delay}s"><b>{h(step["title"])}</b><span>{h(step["question"])}</span></div></div>'
            add(line['label']+' · 追问',color,body,'outline',group=group,target=len(steps)-1)
        for j,step in enumerate(steps):
            prefix=lab
            body=f'<div class="label">{h(prefix)}</div><article><h2>{h(step["title"])}</h2><div class="subquestion">{h(step["question"])}</div>'+paragraphs(step['body'])+'</article>'
            if len(steps)>1:
                body+='<div class="track">'
                for k,item in enumerate(steps):
                    current=' aria-current="step"' if k==j else ''
                    body+=f'<span{current}>{h(item["short"])}</span>'
                body+='</div>'
            add(line['label']+' · '+step['title'],color,body,'thread',group=group,target=j)
        if 'answer' in line:
            answer = line['answer']
            if not isinstance(answer, list) or not answer or not all(isinstance(s, str) and s.strip() for s in answer):
                raise ValueError('主线综合回答须为非空段落数组')
            body = title(lab+' · 综合回答', line['question']) + paragraphs(answer)
            add(line['label']+' · 综合回答', color, body, 'synthesis', group=group)
    story('connection','不同书籍之间的隐藏联系',5,'shared-question')
    story('change','那些被自己改变的想法',1,'rethink')
    story('tension','那些让你重新思考的不同观点',4,'tension')
    explore=''
    recs=d.get('recommendations',[])
    if len(recs)>3:
        raise ValueError('请按阅读缺口筛选至最多三项推荐')
    if recs:
        lab='继续探索'
        body=title(lab,d.get('recommendationsTitle') or ('带着这个问题，接下来读什么？' if len(recs)==1 else '带着这些问题，接下来读什么？'))
        for b in recs:
            url=b.get('url','')
            if url and (urlsplit(url).scheme!='https' or not urlsplit(url).hostname):
                raise ValueError('Expected HTTPS book URL')
            tag='a' if url else 'div'
            attrs=f' href="{html.escape(url)}" target="_blank" rel="noopener noreferrer"' if url else ''
            theme=f'<span class="topic">{h(b["theme"])}</span>' if b.get('theme') else ''
            byline=' · '+h(b['author']) if b.get('author') else ''
            help_text=('建议回读。' if b.get('reread') else '')+b['help']
            body+=f'<{tag} class="rec"{attrs}>{image(b,root)}<span>{theme}<strong>{h(b["question"])}</strong><em>{h(b["title"])}{byline}</em><small>{h(help_text)}</small></span></{tag}>'
        explore=body
    known={book['question'].strip() for book in recs}
    remaining=list(dict.fromkeys(q.strip() for q in followups if q.strip() and q.strip() not in known))
    if remaining:
        explore+=title('延伸阅读' if recs else '继续探索','还有什么值得继续追问？')+paragraphs(remaining)
    discovery = d.get('discovery')
    if discovery and discovery.get('title', '').strip() and any(
        line.strip() for line in discovery.get('body', [])
    ):
        caption = discovery.get('label') or '你的思考方式'
        if caption == '阅读中的意外发现':
            caption = '你的思考方式'
        add(caption, 0, title(caption, discovery['title']) +
            paragraphs(discovery['body']), 'reflection',theme='discovery')
    end=d['closing']
    closing_label=end.get('label') or ('年度阅读书签' if d.get('title','年度阅读报告')=='年度阅读报告' else '阅读书签')
    if closing_label in ('年度认知画像','认知画像'):
        closing_label='阅读书签'
    lab=label+' · '+str(year)+' · '+closing_label
    parts=end['title'].splitlines()
    keyword=len(parts)==2 and parts[1].startswith(('「','“','《','『'))
    body=title(lab,end['title'])
    if keyword:
        body=body.replace('<br>'+h(parts[1])+'</h2>', '<br><span>'+h(parts[1])+'</span></h2>')
    body+=paragraphs(end['body'])
    stamp='<br>'.join(h(x) for x in (d.get('stamp'),period) if x)
    if stamp:
        body+=f'<small class="stamp">{stamp}</small>'
    entry=('<button class="control" id="explore" aria-haspopup="dialog">'+('看看接下来可以读什么' if recs else '继续探索')+'</button>') if explore else ''
    add(lab,0,body+'<button class="control" id="save">保存阅读书签</button>'+entry+'<button class="control" data-go="0">重读</button>','center closing',theme='end')
    poster=dict(keyword=keyword,label=lab,title=end['title'],body=[x[2:] if x[:2] in ('> ','* ','~ ') else x for x in end['body']],period=period,stats=d.get('stamp',''))
    content=json.dumps(dict(cover=cover,header=header,pages=pages,posterText=poster,explore=explore),ensure_ascii=False).replace('<',r'\u003c')
    template=Path(__file__).resolve().parents[1]/'assets/report.html'
    return template.read_text(encoding='utf-8').replace('__REPORT_JSON__',content),len(pages)

if __name__=='__main__':
    if len(sys.argv)!=3:
        sys.exit('render.py input.json output.html')
    src,dst=map(Path,sys.argv[1:])
    if dst.suffix.lower()!='.html' or dst.resolve()==src.resolve():
        sys.exit('Choose an HTML output path')
    content,n=build(json.loads(src.read_text(encoding='utf-8')),src.resolve().parent)
    dst.write_text(content,encoding='utf-8')
    print(f'{n} 页 · {dst.resolve()}')
