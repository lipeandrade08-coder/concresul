"""Generate static service and city pages plus the public sitemap."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

source = Path(__file__).resolve().parent
dist = source.parent / 'dist'
home = (dist / 'index.html').read_text('utf8')
base = re.search(r'rel="canonical" href="([^"]+)"', home)[1].rstrip('/')
logo = re.search(r'<symbol id="brand-mark".*?</symbol>', home)[0]
business = json.loads(re.search(r'application/ld\+json">(.*?)</script>', home, re.S)[1])['@graph']
business = next(x for x in business if x['@type']=='LocalBusiness')
business.pop('hasOfferCatalog')
paths = ['/', '/en/', '/es/']


def save(path, content):
    path = dist / path
    if '--check' in sys.argv:
        if not path.exists() or path.read_text('utf8') != content:
            raise SystemExit(f'Atualize {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf8')


def records(section):
    return {f'/{section}/{row.split("|")[0]}/': row.split('|')[1:]
            for row in (source / (section+'.txt')).read_text('utf8').splitlines()
            if row and not row.startswith('#')}


cities = records('cidades')
services = records('servicos')
photos = ['betoneira-vw-27260', 'betoneira-iveco', 'concresul_bomba_estacionaria']
details = [
    'Veja como calcular o volume em m³, informar o FCK e comparar propostas de concreto usinado da Concresul em Piraí e no Médio Paraíba.',
    'Programe a entrega de concreto com betoneira em Piraí e região. Confira acesso, horário de descarga e número de viagens com a Concresul.',
    'Consulte o bombeamento de concreto com bomba estacionária em Piraí e região. Veja como informar distância, desnível e volume à Concresul.'
]


def links(items, current):
    return ''.join(f'<a href="{path}">{row[0]}</a>' for path,row in items.items() if path!=current)


def render(path, row):
    name, focus, intro, question, answer, field, *extra = row
    city = path in cities
    title = f'Concreto usinado em {name}, RJ' if city else name+' em Piraí e região'
    index = list(cities).index(path)%2 if city else list(services).index(path)
    desc = (f'Concreto usinado em {name}, RJ. {focus}. Consulte a Concresul sobre entrega e bombeamento para sua obra.' if city else details[index])
    if city and name=='Piraí':
        desc='Consulte a usina de Arrozal sobre entrega de concreto em Piraí. Confira os dados para agendar a betoneira e pedir um orçamento por m³.'
    url = base+path
    img = '/assets/'+photos[index]+'.webp'
    alt = 'Bomba estacionária da Concresul' if index==2 else 'Caminhão betoneira da Concresul'
    section,anchor = ('Cidades','cidades') if city else ('Serviços','servicos')
    area = {'@type':'City','name':name+', RJ, Brasil'} if city else business['areaServed']
    service = {'@type':'Service','@id':url+'#servico','name':title,'url':url,
               'serviceType':'Concreto usinado' if city else name,'areaServed':area,
               'provider':{'@id':business['@id']},'description':desc}
    crumbs = [('Início',base+'/'),(section,base+'/#'+anchor),(name,url)]
    graph = [business,service,{'@type':'WebPage','url':url,'name':title,'inLanguage':'pt-BR',
             'description':desc,'mainEntity':{'@id':service['@id']},'image':base+img},
             {'@type':'BreadcrumbList','itemListElement':[
                 {'@type':'ListItem','position':i,'name':label,'item':link}
                 for i,(label,link) in enumerate(crumbs,1)]}]
    schema = json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,indent=2)
    subject = 'concreto usinado em '+name if city else name.lower()
    message = f'Olá, Concresul! Quero consultar {subject}.\n'+('Bairro ou CEP' if city else 'Cidade e bairro')+f': \n{field}: \nData prevista: '
    if city:
        message += '\nVolume estimado (m³): '
    wa = 'https://wa.me/5524999851277?text='+quote(message)
    more = ''.join(f'<h3>{q}</h3><p>{a}</p>' for q,a in zip(extra[::2],extra[1::2]))
    if name=='Resende':
        more += '<a class="ref" href="https://resende.rj.gov.br/index.php/turismo/4">Fonte sobre o distrito · Prefeitura de Resende</a>'
    headline = f'Concreto usinado <em>em {name}, RJ</em>' if city else f'{name} <em>em Piraí e região</em>'
    lead = intro
    if city:
        intro = f'Para consultar uma entrega de concreto em {name}, envie à Concresul o endereço da obra, o volume estimado e a data desejada. A equipe confirma a viabilidade do trajeto a partir de Arrozal, em Piraí.'
    heading = 'Como consultar a entrega' if city else focus
    faq = (f'<p>{intro}</p>' if city else '') + f'<h3>{question}</h3><p>{answer}</p>'
    target = '/?cidade='+path.split('/')[2] if city else '/?servico='+path.split('/')[2]
    return f'''<!doctype html>
<html lang="pt-BR"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Concresul</title>
<meta name="description" content="{desc}">
<meta name="robots" content="max-image-preview:large">
<link rel="canonical" href="{url}">
<meta property="og:locale" content="pt_BR"><meta property="og:type" content="website">
<meta property="og:title" content="{title} | Concresul"><meta property="og:site_name" content="Concresul">
<meta property="og:url" content="{url}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="{base+img}"><meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.svg">
<link rel="stylesheet" href="/guias.css">
<script type="application/ld+json">{schema}</script>
</head><body>
<svg class="svg-library" aria-hidden="true">{logo}</svg>
<header class="container top"><a class="brand" href="/" aria-label="Concresul, início"><svg aria-hidden="true"><use href="#brand-mark"/></svg><span>Concre<strong>sul</strong></span></a>
<nav><a href="/#servicos">Serviços</a><a href="/#cidades">Cidades</a><a href="{target}#calcular">Calcular volume</a></nav>
<a class="button" href="{wa}">WhatsApp</a><a class="visit-plant" href="/#video">▶ Ver usina</a></header>
<main>
<div class="cover"><div class="container split">
<div><nav aria-label="Caminho da página"><a href="/">Início</a> / <a href="/#{anchor}">{section}</a> / {name}</nav>
<h1>{headline}</h1><p>{lead}</p>
<a class="button" href="{wa}">Pedir orçamento no WhatsApp</a>
<a class="guide-action" href="{target}#orcamento">Preencher dados da obra →</a></div>
<img src="{img}" srcset="/assets/{photos[index]}-600.webp 600w, /assets/{photos[index]}-840.webp 840w, {img} {1280 if index==2 else 1100}w" sizes="(max-width:850px) min(80vw, 340px), 43vw" alt="{alt}" fetchpriority="high"></div></div>
<div class="container content"><article><h2>{heading}</h2>{faq}{more}</article>
<aside><h2>Prepare seu pedido</h2><ul><li>{'Bairro ou CEP em '+name if city else 'Cidade e bairro da obra'}</li><li>{field}</li><li>Data prevista para concretar</li></ul>
<a href="{target}#calcular">Calcular volume em m³ →</a><a href="{target}#orcamento">Preencher orçamento →</a></aside></div>
<section class="container guide"><h2>{'Serviços da Concresul' if city else 'Outros serviços'}</h2>
<div class="directory">{links(services,path)}</div>
<h2>{'Outras cidades' if city else 'Consulte a entrega na sua cidade'}</h2>
<div class="directory">{links(cities,path)}</div></section></main>
<footer><div class="container"><a href="/#localizacao">Concresul · Usina em Arrozal, Piraí – RJ</a><a href="tel:+552433332185">(24) 3333-2185</a><span class="site-credit"><span>Desenvolvido por</span><a class="studio" href="https://www.2typetecnologia.com.br/" target="_blank" rel="noopener noreferrer"><img src="/assets/2type-logo.jpg" alt="" width="40" height="40" loading="lazy">2Type Tecnologia</a><a href="https://www.instagram.com/2typeofc/" target="_blank" rel="noopener noreferrer"><strong>@2typeofc</strong></a></span></div></footer>
<nav class="contact-dock" aria-label="Atalhos da obra">
<a href="tel:+552433332185"><svg class="icon" aria-hidden="true" viewBox="0 0 24 24"><path d="M5 3h4l2 5-3 2a14 14 0 0 0 6 6l2-3 5 2v4a2 2 0 0 1-2 2C10 21 3 14 3 5Z"/></svg>Ligar</a>
<a href="{target}#calcular">Calcular m³</a>
<a class="button" href="{wa}">Orçamento</a></nav>
</body></html>
'''


for path,row in {**services,**cities}.items():
    assert path in home, f'Falta link na página inicial: {path}'
    paths.append(path)
    save(path.strip('/')+'/index.html',render(path,row))
save('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
     ''.join(f'  <url><loc>{base}{p}</loc></url>\n' for p in paths)+'</urlset>\n')
