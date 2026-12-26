import csv,json,glob,collections,statistics,datetime
from pathlib import Path
def read(k):return list(csv.DictReader(open(k)))
q=json.load(open('data/audit.json'))
d=sum([read(k) for k in sorted(glob.glob('data/*.csv'))],[])
scores=read('scores.csv')
back=read('backtest.csv')
future=read('future.csv')
keys=list(d[0])[1:]
def n(x):return f'{x:,.0f}'.replace(',',' ')
def dec(x):return f'{x:.2f}'.replace('.',',')
def pct(x):return dec(x*100)+' %'
def table(h,rows):
 return '<div class="scroll"><table><tr>'+''.join('<th>'+v+'</th>' for v in h.split('|'))+'</tr>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</table></div>'
def metrics(rows):
 return [statistics.mean(float(x[k]) for x in rows) for k in ('mae','bias','rmsse')]+[sum(float(x['ae']) for x in rows)/sum(float(x['units']) for x in rows)]
names={'Naif7':'Dernière semaine','Moyenne4':'Moyenne sur 4 semaines','ARIMA':'ARIMA','SARIMA':'SARIMA','choice':'Choix par série'}
def comparison(w):
 return {k:metrics([x for x in scores if x['window'] in w and (x['selected']=='TRUE' if k=='choice' else x['model']==k)]) for k in names}
def display(m):
 return table('Méthode|MAE|Biais|RMSSE|WAPE',[[names[k],dec(a),dec(b),f'{c:.4f}'.replace('.',','),pct(e)] for k,(a,b,c,e) in m.items()])
val=comparison('1234');test=comparison('5')
chosen=[x for x in scores if x['window']=='5' and x['selected']=='TRUE']
freq=collections.Counter(x['model'] for x in chosen)
cats=['FOODS','HOBBIES','HOUSEHOLD']
total={k:sum(int(x[k]) for x in d) for k in keys}
assert sum(total.values())==q['units'] and len(chosen)==30
cat={c:sum(total[k] for k in keys if k.endswith(c)) for c in cats}
week=[[] for _ in range(7)]
for x in d:week[datetime.date.fromisoformat(x['date']).weekday()].append(sum(int(x[k]) for k in keys))
avg=list(map(statistics.mean,week))
def bars(data):
 return ''.join(f'<div class="row"><span>{k}</span><div><i style="width:{v/max(data.values())*100}%"></i></div><b>{n(v)}</b></div>' for k,v in data.items())
data={}
for k in keys:
 a=[x for x in back if x['series']==k]
 b=[float(x['forecast']) for x in future if x['series']==k]
 data[k]=[names[a[0]['model']],[int(float(x['actual'])) for x in a],[float(x['pred']) for x in a],b]
assert all(len(a)==28 for x in data.values() for a in x[1:])
css="""*{box-sizing:border-box}body{max-width:980px;margin:auto;padding:3%;font:17px/1.6 system-ui;color:#0b1640}header{background:#0b1640;padding:5%;border-top:6px solid #3ddc97;color:white}h1{font-size:clamp(34px,5vw,56px);line-height:1.04;max-width:780px}small{color:#66efbe;letter-spacing:1px}nav,section{display:flex;flex-wrap:wrap;gap:14px;margin:20px 0}article{flex:1;background:#edf3ff;min-width:170px;padding:18px}strong,output{font-size:clamp(22px,3vw,30px);display:block;font-weight:bold}h2{font-size:28px;line-height:1.2;color:#2541b2;margin-top:2em}a{color:#2541b2}aside{background:#e2fff4;border-left:5px solid #139270;padding:18px}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:15px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:9px;white-space:nowrap;border-bottom:1px solid #dee5ee}th:first-child,td:first-child{text-align:left}th{background:#edf3ff}tr:hover{background:#edf9ff}footer{margin-top:42px;font-size:15px;border-top:2px solid #0b1640}label{flex:1;font-size:15px;min-width:165px}select,input{display:block;width:100%;margin-top:6px;padding:9px;font:inherit;color:#0b1640}svg{width:100%;fill:#0b1640}summary{cursor:pointer;background:#edf3ff;padding:12px}.row{display:grid;grid-template-columns:24% 48% 24%;align-items:center;gap:2%;font-size:15px;margin:9px 0}.row b{text-align:right}.row i{display:block;height:14px;background:#2541b2}.row div{background:#edf3ff}"""
js="""const data=DATA,el=k=>document.getElementById(k),fmt=v=>v.toLocaleString('fr-FR',{maximumFractionDigits:0});
function draw(){
 const [m,a,b,c]=data[el('series').value],peak=Math.max(...a,...b,...c),x=i=>65+670*i/55,y=v=>215-185*v/peak;
 const line=(arr,offset,color)=>'<polyline stroke="'+color+'" stroke-width="3" fill="none" points="'+arr.map((v,i)=>x(i+offset)+','+y(v)).join(' ')+'"/>';
 el('chart').innerHTML=[0,.5,1].map(k=>'<path d="M65 '+y(peak*k)+' H735" stroke="#d8deee"/><text x="0" y="'+(5+y(peak*k))+'">'+fmt(peak*k)+'</text>').join('')+'<path d="M400 10 V215" stroke="#8995ae" stroke-dasharray="5 5"/>'+line(a,0,'#0b1640')+line(b,0,'#5266ea')+line(c,28,'#008762')+'<text x="130" y="242">Test • 28 jours</text><text x="498" y="242">Projection • 28 jours</text>';
 el('model').textContent=m+' • '+fmt(c.reduce((s,v)=>s+v,0))+' unités prévues sur 28 jours';
 const val=(id,max)=>Math.min(max,Math.max(0,+el(id).value)),h=Math.max(1,Math.floor(val('lead',21)))+Math.floor(val('extra',7)),qty=Math.max(0,Math.ceil(c.slice(0,h).reduce((s,v)=>s+v,0)-val('inventory',1e9)));
 el('order').textContent=fmt(qty)+' unités';el('cost').textContent=(qty*val('price',1e6)).toLocaleString('fr-FR',{style:'currency',currency:'USD'});
 el('period').textContent='Couverture visée sur '+h+' jours';
}
document.querySelectorAll('input,select').forEach(e=>e.oninput=draw);draw()""".replace('DATA',json.dumps(data,ensure_ascii=False))
price=table('Semaine complète|Comparaisons|Avant (unités)¹|Après (unités)¹|Variation',[[label,n(i),dec(a/i),dec(b/i),pct(b/a-1)] for label,(i,a,b) in zip(['Prix en baisse','Prix inchangé'],q['comparison'])])
summary=table('Série|Modèle retenu|MAE|Biais|RMSSE',[[x['series'],names[x['model']],*[dec(float(x[k])) for k in ['mae','bias','rmsse']]] for x in chosen])
s=f"""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Walmart M5 • Axel Loukou</title><style>{css}</style>
<header><small>AXEL LOUKOU　 /　 PRÉVISION DES VENTES　 /　 06</small><h1>Combien d’unités prévoir pour les 28 prochains jours ?</h1>Walmart M5 • Californie, Texas et Wisconsin • Étude en R</header>
<nav><a href="#stock">Simulateur</a><a href="#ventes">Ventes</a><a href="#prix">Prix</a><a href="#modeles">Prévisions</a><a href="#source">Méthode</a></nav>
<section><article><strong>{n(q['units'])}</strong>unités vendues</article><article><strong>30 séries</strong>10 magasins × 3 familles</article><article><strong>{pct(test['choice'][3])}</strong>erreur pondérée en test</article></section>
<aside>Pour 16 séries, la validation retient SARIMA. Pour 14 autres, elle retient la moyenne des quatre mêmes jours de semaine précédents. Sur le test final, ce choix réduit l’erreur absolue moyenne de {pct(1-test['choice'][0]/test['Naif7'][0])} par rapport à la répétition de la dernière semaine. SARIMA seul fait légèrement mieux en volume, mais sous-estime en moyenne les ventes de 35 unités par jour et par série.</aside>
<h2 id="stock">01　Préparer le réapprovisionnement</h2>
<p>À gauche, le test du 23 mai au 19 juin 2016 compare les <b>ventes observées</b> aux <b style="color:#5266ea">prévisions en bleu</b>. À droite, la <b style="color:#008762">projection verte</b> du 20 juin au 17 juillet 2016 utilise les ventes disponibles au 19 juin. Aucune vente réelle de cet horizon ne figure dans l’étude.</p>
<label>Magasin et famille<select id="series">{''.join(f'<option>{k}</option>' for k in keys)}</select></label>
<h3 id="model"></h3><svg id="chart" role="img" aria-label="Ventes quotidiennes en unités, test et projection" viewBox="0 0 760 260"></svg>
<section><label>Délai en jours<input id="lead" type="number" min="1" max="21" value="7"></label><label>Jours de sécurité<input id="extra" type="number" min="0" max="7" value="3"></label><label>Stock et encours<input id="inventory" type="number" min="0" value="5000"></label><label>Coût unitaire ($)<input id="price" type="number" min="0" step="0.1" value="2"></label></section>
<aside id="period"></aside><section><article>Besoin supplémentaire<output id="order"></output></article><article>Budget indicatif<output id="cost"></output></article></section>
<p>Le calcul additionne les ventes prévues sur le délai et la sécurité, retranche le stock disponible et les livraisons attendues à temps, puis arrondit le solde positif à l’unité supérieure. Les quatre entrées sont hypothétiques. La couverture de sécurité n’assure aucun niveau de service chiffré. Une commande réelle nécessite des stocks, des délais et des coûts par article.</p>
<h2 id="ventes">02　Quand les magasins vendent-ils le plus ?</h2>
<p>Du 29 janvier 2011 au 19 juin 2016, les produits alimentaires représentent {pct(cat['FOODS']/q['units'])} des unités vendues. La somme des quantités multipliées par les prix hebdomadaires atteint environ {n(q['gross'])} $ sur la période. Il s’agit d’une estimation du chiffre d’affaires, hors information de marge.</p>
<h3>Unités vendues par famille</h3>{bars(cat)}
<h3>Ventes moyennes par jour, tous magasins réunis</h3>{bars(dict(zip(['Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi','Dimanche'],avg)))}
<p>Les deux jours du week-end dépassent chacun 41 000 unités en moyenne. La structure hebdomadaire explique l’intérêt de comparer un modèle saisonnier à des références qui conservent le jour de semaine.</p>
<details><summary>Volumes par magasin sur la période</summary>{bars({k:sum(v for key,v in total.items() if key.startswith(k+'_')) for k in sorted(set(k.rsplit('_',1)[0] for k in keys))})}</details>
<h2 id="prix">03　Que se passe-t-il quand le prix baisse ?</h2>
{price}
<p>¹ Moyenne des unités par article, magasin et semaine. On compare deux semaines complètes consécutives du même article dans le même magasin avec deux prix disponibles. Les hausses de prix sont exclues de ce tableau.</p>
<p>La hausse de volume associée aux baisses de prix peut aussi refléter les fêtes, la saison ou le choix des articles concernés. Le fichier ne permet pas de confirmer chaque promotion. Pour mesurer son effet propre, comparer des magasins témoins sur les mêmes références et les mêmes dates. Les prix futurs n’entrent pas dans les prévisions.</p>
<h2 id="modeles">04　Quel modèle choisir ?</h2>
<p>Les quatre premières fenêtres consécutives de 28 jours servent à sélectionner la plus faible RMSSE moyenne pour chaque série. La cinquième évalue les choix obtenus. À chaque date, les calculs utilisent uniquement le passé. Après des avertissements numériques lors du premier test, le modèle non saisonnier a été simplifié. Ce test a donc aussi servi au diagnostic. Les deux modèles ARIMA sont ajustés sur les 364 derniers jours par moindres carrés conditionnels.</p>
<ul><li>Dernière semaine : répéter quatre fois les sept derniers jours.</li><li>Moyenne sur quatre semaines : moyenner les quatre derniers lundis pour prévoir chaque lundi, et ainsi de suite.</li><li>ARIMA(1,1,0) : modéliser les variations quotidiennes sans cycle hebdomadaire explicite.</li><li>SARIMA(1,0,0)(0,1,1) à période 7 : travailler sur l’écart au même jour de la semaine précédente. Les prévisions négatives sont ramenées à zéro.</li></ul>
<details><summary>Quatre fenêtres de validation • 120 séries-fenêtres</summary>{display(val)}</details>
<h3>Test final • 840 observations</h3>{display(test)}
<p>La MAE mesure l’erreur absolue moyenne en unités. Le biais est la prévision moins la vente observée. Le RMSSE divise l’erreur quadratique moyenne par la moyenne des carrés des variations journalières historiques depuis la première vente, puis prend la racine. Il est moyenné à poids égaux entre séries. Le WAPE divise la somme des erreurs absolues par le volume réel total. Ces indicateurs diffèrent du classement officiel M5, qui pondère plusieurs niveaux hiérarchiques.</p>
<aside>La sélection par série équilibre les erreurs à l’échelle globale. Un biais moyen presque nul peut masquer des déficits dans certains magasins. Pour planifier les stocks, suivre séparément les sous-prévisions, les ruptures et les coûts de surstock.</aside>
<details><summary>Résultats détaillés des 30 séries</summary>{summary}</details>
<h2 id="source">05　Données et contrôles</h2>
<p>{n(q['rows'])} couples article-magasin distincts, {n(q['skus'])} articles, {n(q['days'])} jours consécutifs et {n(q['price_rows'])} lignes de prix. Les quantités agrégées correspondent au total du fichier. Aucune unité vendue ne manque de prix. Sur les {n(q['days']*q['rows'])} cases quotidiennes, {n(q['zeros'])} valent zéro. Un zéro peut refléter une absence de demande, une rupture ou un article non référencé. Les ventes ne mesurent donc pas toute la demande potentielle.</p>
<p>Les paramètres de prix et de stock du simulateur sont indépendants des données historiques. La validation porte sur une période courte, sans variable explicative de fêtes ou d’événements. Pour généraliser les conclusions, répéter les tests sur plusieurs saisons.</p>
<footer><p>Axel Loukou • <a href="https://github.com/aayloukou/retail-sales-forecasting">Code R, application Shiny et contrôles</a> • <a href="https://www.kaggle.com/competitions/m5-forecasting-accuracy">Walmart M5</a> • <a href="https://github.com/Nixtla/m5-forecasts">Archive Nixtla</a></p></footer><script>{js}</script></html>"""
Path('docs').mkdir(exist_ok=True)
Path('docs/index.html').write_text(s)

from comparison import publish
publish()
