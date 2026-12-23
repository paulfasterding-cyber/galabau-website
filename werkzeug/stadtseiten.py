#!/usr/bin/env python3
# Erzeugt die Stadt-Landingpages aus werkzeug/staedte.json.
# Aufruf aus dem Ordner live/:  python3 werkzeug/stadtseiten.py
import json, math, os, re, html, datetime

BASIS   = "https://neukundenallianz.de"          # spaeter: https://neukundenallianz.de
MARKE   = "Neukunden Allianz"
FIRMA   = "Fastra One"
ORT     = {"strasse":"Am Flachsgraben 9","plz":"30657","stadt":"Hannover"}
HEUTE   = datetime.date.today().isoformat()
ROOT    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _aus_impressum():
    """Telefon und E-Mail stehen nur an einer Stelle gepflegt: im Impressum. Von dort holen wir sie."""
    q = open(os.path.join(ROOT, "impressum.html"), encoding="utf-8").read()
    t = re.search(r'tel:([+0-9 ()/-]+)', q)
    m = re.search(r'mailto:([^"\'<>?\s]+)', q)
    return (t.group(1).strip() if t else ""), (m.group(1).strip() if m else "")
TEL, MAIL = _aus_impressum()

UML = {"ä":"ae","ö":"oe","ü":"ue","Ä":"ae","Ö":"oe","Ü":"ue","ß":"ss"}
def schnecke(s):
    for a,b in UML.items(): s = s.replace(a,b)
    s = s.lower()
    s = re.sub(r"\(.*?\)","",s)
    s = re.sub(r"[^a-z0-9]+","-",s).strip("-")
    return s

def km(a,b):
    la1,lo1,la2,lo2 = map(math.radians,[a[2],a[3],b[2],b[3]])
    return 6371*2*math.asin(math.sqrt(math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))

def e(s): return html.escape(str(s), quote=True)

H1 = [
 "Neue Anfragen für Betriebe in {s}.",
 "Mehr Anfragen in {s}. Von Leuten, die auch kaufen.",
 "Planbar neue Kunden in {s}.",
 "Anfragen aus {s}, die zu Aufträgen werden.",
]
LEAD = [
 "Wir bauen für Betriebe in {s} die Strecke, über die passende Anfragen hereinkommen: von der Anzeige über das Formular bis zum Termin im Kalender.",
 "Statt auf Empfehlungen zu warten, läuft in {s} eine Kampagne, die Menschen anspricht, die gerade einen Betrieb wie deinen suchen.",
 "Für Betriebe in {s} und im Umland: Anzeigen, die zur Region passen, ein kurzes Formular und ein Ablauf, der aus Anfragen Termine macht.",
 "Wir sorgen dafür, dass in {s} jede Woche Anfragen ankommen, statt dass der Kalender vom Zufall abhängt.",
]
ANTWORT = [
 "Über bezahlte Anzeigen bei Meta und Google, die auf {s} und das Umland ausgerichtet sind. Die Anzeige spricht ein konkretes Problem an, ein kurzes Formular nimmt die Anfrage auf, und ein fester Ablauf sorgt dafür, dass sie schnell beantwortet wird. Entscheidend ist nicht die Menge, sondern dass sich Leute melden, die den Auftrag wirklich vergeben wollen.",
 "Indem die Nachfrage dort abgeholt wird, wo sie entsteht. In {s} laufen dafür zwei Wege parallel: Google für Menschen, die heute suchen, und Meta für Menschen, die das Thema gerade erst im Kopf haben. Beides zahlt auf dieselbe Strecke ein, am Ende steht ein Termin, nicht nur ein Klick.",
 "Mit einer Kampagne, die auf das Einzugsgebiet von {s} begrenzt ist, einem Formular mit wenigen Fragen und einer schnellen Rückmeldung. Die meisten Anfragen gehen nicht verloren, weil die Werbung schlecht war, sondern weil zu spät zurückgerufen wurde. Genau diese Lücke schließen wir.",
]
WARUM = [
 ("Die Anzeige","Wir schalten in {s} dort, wo deine Leute ohnehin unterwegs sind, und sprechen das Problem an, das sie gerade haben."),
 ("Die Anfrage","Ein kurzes Formular, das niemanden abschreckt. Die tieferen Fragen stellst du im Gespräch, nicht im Browser."),
 ("Der Termin","Die Anfrage landet sofort bei dir. Je schneller du antwortest, desto öfter wird daraus ein Auftrag."),
]
FUER = [
 "Betriebe in {s}, die noch Kapazität haben und sie füllen wollen",
 "Inhaber, die bisher fast nur über Empfehlung gewachsen sind",
 "Dienstleister mit klarem Angebot und einem festen Einzugsgebiet",
 "Alle, die ihre Anfragen nicht mehr dem Zufall überlassen wollen",
]
SCHRITTE = [
 ("01","Erstgespräch","20 Minuten. Wir schauen uns an, welche Anfragen du brauchst und ob {s} als Gebiet dafür trägt."),
 ("02","Aufbau","Wir bauen Kampagne, Formular und Nachfassen auf. Du musst dafür nichts einrichten."),
 ("03","Start","Die Anzeigen gehen live. Die ersten Anfragen kommen meist in den ersten Tagen."),
 ("04","Nachschärfen","Wir sehen, welche Anzeige zieht, und verschieben das Budget dorthin."),
]
BRANCHEN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"branchen.json"),encoding="utf-8"))
RATGEBER = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"ratgeber.json"),encoding="utf-8"))
def ratgeber_links():
    return "".join(f'<a href="/ratgeber-{r["slug"]}.html">{e(r["titel"].split(":")[0])}</a>' for r in RATGEBER)

def ratgeberseite(r):
    url = f"{BASIS}/ratgeber-{r['slug']}.html"
    ld = json.dumps([{"@context":"https://schema.org","@type":"Article","@id":url+"#artikel","headline":r["titel"],
       "description":r["besch"],"url":url,"inLanguage":"de-DE","datePublished":"2026-12-23","dateModified":HEUTE,
       "image":f"{BASIS}/nka-logo.png",
       "author":{"@type":"Person","name":"Paul Niklas Fasterding","url":BASIS+"/"},
       "publisher":{"@type":"Organization","@id":BASIS+"/#firma","name":MARKE,"logo":{"@type":"ImageObject","url":f"{BASIS}/nka-logo.png"}},
       "mainEntityOfPage":url},
      {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
         {"@type":"ListItem","position":1,"name":"Startseite","item":BASIS+"/"},
         {"@type":"ListItem","position":2,"name":"Ratgeber","item":BASIS+"/ratgeber.html"},
         {"@type":"ListItem","position":3,"name":r["titel"],"item":url}]}], ensure_ascii=False)
    teile = "".join(f'<h2 style="margin-top:44px">{e(h)}</h2>' + "".join(f'<p style="margin-top:14px">{e(x)}</p>' for x in ps)
                    for h,ps in r["abschnitte"])
    weitere = "".join(f'<a href="/ratgeber-{x["slug"]}.html">{e(x["titel"].split(":")[0])}</a>' for x in RATGEBER if x is not r)
    body = f"""
<main>
<article>
<section class="hero"><div class="wrap" style="max-width:780px">
  <span class="chip"><i></i>Ratgeber</span>
  <h1>{e(r['h1'])}</h1>
  <p class="lead">{e(r['einstieg'])}</p>
  <p class="fuss-klein" style="margin-top:18px">Von Paul Fasterding, Neukunden Allianz · Hannover</p>
</div></section>
<section class="band"><div class="wrap" style="max-width:780px;font-size:17px;line-height:1.7">{teile}</div></section>
</article>
<section><div class="wrap mitte">
  <span class="chip"><i></i>Erstgespräch</span>
  <h2 style="margin-top:18px">Lieber gleich für deinen Betrieb <em class="ak">durchrechnen</em>?</h2>
  <p class="lead" style="margin-top:16px">20 Minuten, kostenlos. Wir schauen uns Angebot, Gebiet und Auftragswert an und sagen dir ehrlich, ob es sich lohnt.</p>
  <div class="hero-knoepfe" style="justify-content:center">
    <a class="knopf" href="/#kontakt">Erstgespräch vereinbaren<span class="pfeil">&rarr;</span></a>
  </div>
</div></section>
</main>
"""
    nah_block = f"""<section class="band"><div class="wrap">
  <span class="chip"><i></i>Weiterlesen</span>
  <div class="orte" style="margin-top:18px">{weitere}<a href="/ratgeber.html">Alle Artikel</a></div>
  <span class="chip" style="margin-top:34px"><i></i>Branchen</span>
  <div class="orte" style="margin-top:18px">{branchen_links()}</div>
</div></section>"""
    return kopf(r["titel"] + " | " + MARKE, r["besch"], url, ld) + body + fuss(nah_block)

def branchen_links():
    return "".join(f'<a href="/neukunden-fuer-{b["slug"]}.html">{e(b["name"])}</a>' for b in BRANCHEN)

def fragen(s):
    return [
 (f"Was kostet Neukundengewinnung in {s}?",
  "Das hängt vom Gebiet und vom Angebot ab. Es gibt zwei Posten: unsere Betreuung und das Werbebudget, das direkt an Google und Meta geht. Beides besprechen wir offen im Erstgespräch, bevor irgendetwas läuft. Ohne Kenntnis deines Angebots wäre jede Zahl hier geraten."),
 (f"Wie schnell kommen die ersten Anfragen aus {s}?",
  "Sobald die Anzeigen laufen, kommen die ersten Anfragen meist innerhalb der ersten Tage. Wie viele es werden, hängt vom Budget, vom Gebiet und vom Angebot ab. Die ersten Wochen dienen dazu, herauszufinden, welche Anzeige in deinem Markt zieht."),
 (f"Arbeitet ihr nur in {s}?",
  f"Nein. Wir arbeiten deutschlandweit, richten die Kampagne aber immer auf ein festes Gebiet aus. Für {s} heißt das: die Stadt und das Umland, so weit du fahren würdest. Dadurch kommen keine Anfragen aus Regionen, die du gar nicht bedienen kannst."),
 ("Was muss ich selbst machen?",
  "Das Erstgespräch, die Freigabe der Texte und das Annehmen der Anfragen. Kampagne, Formular und Auswertung laufen bei uns. Der wichtigste Teil bei dir ist die schnelle Rückmeldung, denn daran entscheidet sich, ob aus einer Anfrage ein Auftrag wird."),
 (f"Warum nicht einfach selbst Anzeigen in {s} schalten?",
  "Kannst du machen. Die meisten Betriebe scheitern nicht am Knopf, sondern daran, dass Anzeige, Formular und Nachfassen nicht zusammenpassen. Genau diese Kette bauen wir als Ganzes und justieren sie nach, solange sie läuft."),
    ]

def kopf(titel, beschreibung, url, jsonld):
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titel)}</title>
<meta name="description" content="{e(beschreibung)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(titel)}">
<meta property="og:description" content="{e(beschreibung)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASIS}/nka-logo.png">
<meta property="og:locale" content="de_DE">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<link rel="icon" href="/nka-logo.png">
<link rel="stylesheet" href="/stil-stadt.css">
<script type="application/ld+json">{jsonld}</script>
</head>
<body>
<header class="kopf"><div class="wrap kopf-innen">
  <a class="marke" href="/"><img src="/nka-logo.png" alt="{MARKE}"></a>
  <nav class="kopf-weg">
    <a href="/#leistungen">Leistungen</a>
    <a href="/#ablauf">Ablauf</a>
    <a href="/branchen.html">Branchen</a>
    <a href="/ratgeber.html">Ratgeber</a>
    <a href="/standorte.html">Standorte</a>
  </nav>
  <span class="kopf-knoepfe"><a class="knopf knopf-still kundenzugang" href="https://nka-kundenportal.pages.dev" rel="noopener">Kundenzugang</a><a class="knopf" href="/#kontakt">Erstgespräch<span class="pfeil">&rarr;</span></a></span>
</div></header>
"""

def fuss(nah_html=""):
    return f"""{nah_html}
<footer class="fuss"><div class="wrap">
  <div class="fuss-innen">
    <a class="marke" href="/"><img src="/nka-logo.png" alt="{MARKE}" style="height:24px"></a>
    <div class="fuss-weg">
      <a href="/">Startseite</a>
      <a href="/branchen.html">Branchen</a>
      <a href="/ratgeber.html">Ratgeber</a>
      <a href="/standorte.html">Standorte</a>
      <a href="/impressum.html">Impressum</a>
      <a href="/datenschutz.html">Datenschutz</a>
    </div>
  </div>
  <p class="fuss-klein">{MARKE} ist ein Geschäftsbereich von {FIRMA}, Inhaber Paul Niklas Fasterding, {ORT['strasse']}, {ORT['plz']} {ORT['stadt']}.</p>
</div></footer>
</body></html>"""

def seite(i, stadt, land, lat, lon, nachbarn):
    s, url = stadt, f"{BASIS}/neukundengewinnung-{schnecke(stadt)}.html"
    titel  = f"Neukundengewinnung in {s} für Betriebe | {MARKE}"
    besch  = (f"Mehr Anfragen für Betriebe in {s}: Anzeigen bei Google und Meta, ein kurzes Formular "
              f"und ein Ablauf, der aus Anfragen Termine macht. Erstgespräch in 20 Minuten.")
    fr = fragen(s)
    anbieter = {"@type":"Organization","name":MARKE,"legalName":f"{FIRMA}, Inhaber Paul Niklas Fasterding",
          "url":BASIS+"/","logo":f"{BASIS}/nka-logo.png",
          "address":{"@type":"PostalAddress","streetAddress":ORT["strasse"],"postalCode":ORT["plz"],
                     "addressLocality":ORT["stadt"],"addressCountry":"DE"}}
    if TEL:  anbieter["telephone"] = TEL
    if MAIL: anbieter["email"] = MAIL
    dienst = {"@context":"https://schema.org","@type":"ProfessionalService","@id":url+"#dienst",
       "name":f"Neukundengewinnung in {s}","url":url,"description":besch,"priceRange":"$$",
       "image":f"{BASIS}/nka-logo.png","provider":anbieter,
       "areaServed":{"@type":"City","name":s,"containedInPlace":{"@type":"AdministrativeArea","name":land},
                     "geo":{"@type":"GeoCoordinates","latitude":lat,"longitude":lon}},
       "serviceType":"Leadgenerierung über Meta Ads und Google Ads","inLanguage":"de-DE"}
    if TEL: dienst["telephone"] = TEL
    ld = json.dumps([dienst,
      {"@context":"https://schema.org","@type":"FAQPage","@id":url+"#fragen",
       "mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in fr]},
      {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
         {"@type":"ListItem","position":1,"name":"Startseite","item":BASIS+"/"},
         {"@type":"ListItem","position":2,"name":"Standorte","item":BASIS+"/standorte.html"},
         {"@type":"ListItem","position":3,"name":s,"item":url}]},
    ], ensure_ascii=False)

    karten = "".join(
      f'<article class="karte"><span class="nr">{n:02d}</span><h3>{e(t)}</h3><p>{e(p.format(s=s))}</p></article>'
      for n,(t,p) in enumerate(WARUM,1))
    schritte = "".join(
      f'<article class="karte" style="background:rgba(255,255,255,.05);border-color:rgba(255,255,255,.12)">'
      f'<span class="nr" style="color:#FF9440">{n}</span>'
      f'<h3 style="color:#fff">{e(t)}</h3>'
      f'<p style="color:rgba(255,255,255,.66)">{e(p.format(s=s))}</p></article>'
      for n,t,p in SCHRITTE)
    fuer = "".join(f"<li>{e(x.format(s=s))}</li>" for x in FUER)
    fragen_html = "".join(f'<div class="frage"><h3>{e(q)}</h3><p>{e(a)}</p></div>' for q,a in fr)
    nah = "".join(f'<a href="/neukundengewinnung-{schnecke(n)}.html">{e(n)}</a>' for n in nachbarn)
    sitz = ("" if s != ORT["stadt"] else
      f'<p style="margin-top:14px">Hannover ist unser Sitz: {e(ORT["strasse"])}, {e(ORT["plz"])} {e(ORT["stadt"])}. '
      'Für Betriebe aus der Region ist deshalb auch ein Termin vor Ort möglich, alle anderen Gespräche laufen per Video.</p>')

    nah_block = f"""<section class="band"><div class="wrap">
  <span class="chip"><i></i>In der Nähe</span>
  <h2 style="margin-top:18px">Betriebe aus der Region um {e(s)}.</h2>
  <p class="lead" style="margin-top:16px">Wir arbeiten deutschlandweit. Diese Städte liegen im selben Einzugsgebiet:</p>
  <div class="orte">{nah}<a href="/standorte.html">Alle Standorte</a></div>
</div></section>"""

    koerper = f"""
<main>
<section class="hero"><div class="wrap">
  <span class="chip"><i></i>{e(s)} · {e(land)}</span>
  <h1>{e(H1[i%len(H1)].format(s=s))}</h1>
  <p class="lead">{e(LEAD[i%len(LEAD)].format(s=s))}</p>
  <div class="hero-knoepfe">
    <a class="knopf" href="/#kontakt">Erstgespräch vereinbaren<span class="pfeil">&rarr;</span></a>
    <a class="knopf knopf-still" href="/#leistungen">So arbeiten wir<span class="pfeil">&rarr;</span></a>
  </div>
  <div class="antwort">
    <h2>Wie bekommen Betriebe in {e(s)} planbar neue Anfragen?</h2>
    <p>{e(ANTWORT[i%len(ANTWORT)].format(s=s))}</p>{sitz}
  </div>
</div></section>

<section class="band"><div class="wrap">
  <span class="chip"><i></i>Die Strecke</span>
  <h2 style="margin-top:18px">Drei Teile, die zusammenpassen <em class="ak">müssen</em>.</h2>
  <p class="lead" style="margin-top:16px">Eine gute Anzeige rettet kein schlechtes Formular. Und das beste Formular bringt nichts, wenn drei Tage niemand zurückruft.</p>
  <div class="raster raster-3">{karten}</div>
</div></section>

<section><div class="wrap">
  <div class="raster raster-2" style="margin-top:0;align-items:center;gap:40px">
    <div>
      <span class="chip"><i></i>Passt das?</span>
      <h2 style="margin-top:18px">Für wen wir in {e(s)} arbeiten.</h2>
      <ul class="haken">{fuer}</ul>
    </div>
    <div class="dunkel">
      <span class="chip"><i></i>Ablauf</span>
      <h2 style="margin-top:16px;font-size:clamp(23px,2.6vw,30px)">Vom ersten Gespräch bis zur ersten Anfrage.</h2>
      <div class="raster raster-2" style="margin-top:26px">{schritte}</div>
    </div>
  </div>
</div></section>

<section><div class="wrap">
  <span class="chip"><i></i>Branchen</span>
  <h2 style="margin-top:18px">Für deine Branche in {e(s)}.</h2>
  <p class="lead" style="margin-top:16px">Jede Branche hat andere Kunden, andere Einwände und eine andere Saison. So gehen wir in den einzelnen Gewerken vor:</p>
  <div class="orte">{branchen_links()}<a href="/branchen.html">Alle Branchen</a></div>
</div></section>

<section class="band"><div class="wrap">
  <span class="chip"><i></i>Häufige Fragen</span>
  <h2 style="margin-top:18px">Was Betriebe aus {e(s)} meistens fragen.</h2>
  <div style="margin-top:30px">{fragen_html}</div>
</div></section>

<section><div class="wrap mitte">
  <span class="chip"><i></i>Erstgespräch</span>
  <h2 style="margin-top:18px">20 Minuten, und du weißt, ob sich das für {e(s)} <em class="ak">rechnet</em>.</h2>
  <p class="lead" style="margin-top:16px">Kein Verkaufsgespräch. Wir schauen uns dein Angebot und dein Gebiet an und sagen dir ehrlich, ob wir dir helfen können.</p>
  <div class="hero-knoepfe" style="justify-content:center">
    <a class="knopf" href="/#kontakt">Anfrage schicken<span class="pfeil">&rarr;</span></a>
  </div>
</div></section>
</main>
"""
    return kopf(titel, besch, url, ld) + koerper + fuss(nah_block)

def branchenseite(b, staedte):
    url = f"{BASIS}/neukunden-fuer-{b['slug']}.html"
    titel = f"Neukunden für {b['name']}: Anfragen über Meta und Google | {MARKE}"
    besch = (f"Neukundengewinnung für {b['kurz']}: Anzeigen bei Meta und Google, ein Formular, das vorsortiert, "
             f"und Nachfassen, bis der Termin steht. Kostenloses Erstgespräch.")
    if len(besch) > 175: besch = besch[:172].rsplit(" ",1)[0] + " …"
    fr = b["fragen"] + [[f"Was kostet Neukundengewinnung für {b['kurz']}?",
        "Es gibt zwei Posten: unsere Betreuung und das Werbebudget, das direkt an Meta und Google geht. "
        "Wie hoch beides sein sollte, hängt von Gebiet, Angebot und Auftragswert ab. Im Erstgespräch bekommst du eine konkrete Zahl."]]
    dienst = {"@context":"https://schema.org","@type":"Service","@id":url+"#dienst",
       "name":f"Neukundengewinnung für {b['name']}","url":url,"description":besch,
       "serviceType":"Leadgenerierung über Meta Ads und Google Ads",
       "audience":{"@type":"BusinessAudience","name":b["kurz"]},
       "areaServed":{"@type":"Country","name":"Deutschland"},
       "provider":{"@type":"ProfessionalService","@id":BASIS+"/#firma","name":MARKE,"url":BASIS+"/"}}
    ld = json.dumps([dienst,
      {"@context":"https://schema.org","@type":"FAQPage","@id":url+"#fragen",
       "mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in fr]},
      {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
         {"@type":"ListItem","position":1,"name":"Startseite","item":BASIS+"/"},
         {"@type":"ListItem","position":2,"name":"Branchen","item":BASIS+"/branchen.html"},
         {"@type":"ListItem","position":3,"name":b["name"],"item":url}]}], ensure_ascii=False)
    auf = "".join(f'<article class="karte"><span class="nr">{n:02d}</span><p>{e(t)}</p></article>' for n,t in enumerate(b["aufhaenger"],1))
    form = "".join(f"<li>{e(x)}</li>" for x in b["formular"])
    fragen_html = "".join(f'<div class="frage"><h3>{e(q)}</h3><p>{e(a)}</p></div>' for q,a in fr)
    andere = "".join(f'<a href="/neukunden-fuer-{x["slug"]}.html">{e(x["name"])}</a>' for x in BRANCHEN if x is not b)
    gross = "".join(f'<a href="/neukundengewinnung-{schnecke(n)}.html">{e(n)}</a>' for n in staedte[:16])
    body = f"""
<main>
<section class="hero"><div class="wrap">
  <span class="chip"><i></i>Branche · {e(b['name'])}</span>
  <h1>{e(b['h1'])}</h1>
  <p class="lead">{e(b['lead'])}</p>
  <div class="hero-knoepfe">
    <a class="knopf" href="/#kontakt">Erstgespräch vereinbaren<span class="pfeil">&rarr;</span></a>
    <a class="knopf knopf-still" href="/#ablauf">So läuft es ab<span class="pfeil">&rarr;</span></a>
  </div>
  <div class="antwort">
    <h2>Woran die Neukundengewinnung für {e(b['name'])} meistens scheitert.</h2>
    <p>{e(b['problem'])}</p>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <span class="chip"><i></i>Die Anzeige</span>
  <h2 style="margin-top:18px">Aufhänger, die in dieser Branche <em class="ak">ziehen</em>.</h2>
  <p class="lead" style="margin-top:16px">Beispiele, mit denen wir starten würden. Welcher davon in deinem Markt gewinnt, zeigt erst der Test.</p>
  <div class="raster raster-3">{auf}</div>
</div></section>

<section><div class="wrap">
  <div class="raster raster-2" style="margin-top:0;align-items:start;gap:40px">
    <div>
      <span class="chip"><i></i>Das Formular</span>
      <h2 style="margin-top:18px">Fragen, die vorsortieren.</h2>
      <p class="lead" style="margin-top:16px">Kurz genug fürs Handy, aber so, dass du vor dem Rückruf weißt, worum es geht.</p>
      <ul class="haken">{form}</ul>
    </div>
    <div class="dunkel">
      <span class="chip"><i></i>Kanäle und Saison</span>
      <h2 style="margin-top:16px;font-size:clamp(23px,2.6vw,30px);color:#fff">Meta, Google und der richtige Zeitpunkt.</h2>
      <p style="margin-top:18px;color:rgba(255,255,255,.75)">{e(b['kanal'])}</p>
      <p style="margin-top:14px;color:rgba(255,255,255,.75)">{e(b['saison'])}</p>
    </div>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <span class="chip"><i></i>Häufige Fragen</span>
  <h2 style="margin-top:18px">Was {e(b['kurz'])} uns meistens fragen.</h2>
  <div style="margin-top:30px">{fragen_html}</div>
</div></section>

<section><div class="wrap mitte">
  <span class="chip"><i></i>Erstgespräch</span>
  <h2 style="margin-top:18px">20 Minuten, und du weißt, ob es sich für deinen Betrieb <em class="ak">rechnet</em>.</h2>
  <p class="lead" style="margin-top:16px">Wir schauen uns Angebot, Gebiet und Auftragswert an und sagen dir ehrlich, ob wir helfen können.</p>
  <div class="hero-knoepfe" style="justify-content:center">
    <a class="knopf" href="/#kontakt">Anfrage schicken<span class="pfeil">&rarr;</span></a>
  </div>
</div></section>
</main>
"""
    nah_block = f"""<section class="band"><div class="wrap">
  <span class="chip"><i></i>Weitere Branchen</span>
  <div class="orte" style="margin-top:18px">{andere}<a href="/branchen.html">Alle Branchen</a></div>
  <span class="chip" style="margin-top:34px"><i></i>Ratgeber</span>
  <div class="orte" style="margin-top:18px">{ratgeber_links()}</div>
  <span class="chip" style="margin-top:34px"><i></i>Standorte</span>
  <div class="orte" style="margin-top:18px">{gross}<a href="/standorte.html">Alle Standorte</a></div>
</div></section>"""
    return kopf(titel, besch, url, ld) + body + fuss(nah_block)

def main():
    daten = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"staedte.json"),encoding="utf-8"))
    namen = []
    for i,st in enumerate(daten):
        nah = sorted((x for x in daten if x[0]!=st[0]), key=lambda x: km(st,x))[:7]
        inhalt = seite(i, st[0], st[1], st[2], st[3], [n[0] for n in nah])
        datei = f"neukundengewinnung-{schnecke(st[0])}.html"
        open(os.path.join(ROOT,datei),"w",encoding="utf-8").write(inhalt)
        namen.append((st[0], st[1], datei))
    print(f"{len(namen)} Stadtseiten geschrieben")

    nach_land = {}
    for n,b,d in namen: nach_land.setdefault(b,[]).append((n,d))
    bloecke = ""
    for land in sorted(nach_land):
        orte = "".join(f'<a href="/{d}">{e(n)}</a>' for n,d in sorted(nach_land[land]))
        bloecke += ('<div style="margin-top:34px"><h3 style="font-family:Geist,sans-serif;font-size:15px;'
                    'letter-spacing:.1em;text-transform:uppercase;color:#8D8D8D">'
                    f'{e(land)}</h3><div class="orte">{orte}</div></div>')
    url = f"{BASIS}/standorte.html"
    ld = json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":"Standorte",
      "url":url,"about":{"@type":"Service","name":"Neukundengewinnung für Betriebe"},
      "hasPart":[{"@type":"WebPage","name":f"Neukundengewinnung in {n}","url":f"{BASIS}/{d}"} for n,b,d in namen]},
      ensure_ascii=False)
    body = f"""
<main>
<section class="hero"><div class="wrap">
  <span class="chip"><i></i>Standorte</span>
  <h1>Wo wir <em class="ak">arbeiten</em>.</h1>
  <p class="lead">Wir arbeiten deutschlandweit und richten jede Kampagne auf ein festes Einzugsgebiet aus. Such dir deine Stadt.</p>
</div></section>
<section class="band"><div class="wrap">{bloecke}</div></section>
</main>"""
    open(os.path.join(ROOT,"standorte.html"),"w",encoding="utf-8").write(
        kopf("Standorte: Neukundengewinnung in ganz Deutschland | "+MARKE,
             "Alle Städte, in denen wir Betriebe bei der Neukundengewinnung über Meta Ads und Google Ads begleiten.",
             url, ld) + body + fuss())
    print("standorte.html geschrieben")

    for b in BRANCHEN:
        open(os.path.join(ROOT,f"neukunden-fuer-{b['slug']}.html"),"w",encoding="utf-8").write(
            branchenseite(b, [n for n,_,_ in namen]))
    burl = f"{BASIS}/branchen.html"
    karten = "".join(f'<a class="karte" href="/neukunden-fuer-{b["slug"]}.html" style="display:block;text-decoration:none;color:inherit">'
                     f'<h3>{e(b["name"])}</h3><p>{e(b["lead"])}</p></a>' for b in BRANCHEN)
    bld = json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":"Branchen","url":burl,
      "hasPart":[{"@type":"WebPage","name":f"Neukunden für {b['name']}","url":f"{BASIS}/neukunden-fuer-{b['slug']}.html"} for b in BRANCHEN]},
      ensure_ascii=False)
    bbody = f"""
<main>
<section class="hero"><div class="wrap">
  <span class="chip"><i></i>Branchen</span>
  <h1>Für wen wir <em class="ak">arbeiten</em>.</h1>
  <p class="lead">Die Mechanik ist überall gleich: Angebot, Anzeige, Formular, Nachfassen. Was sich unterscheidet, sind die Kunden, ihre Einwände und der richtige Zeitpunkt. So gehen wir in den einzelnen Branchen vor.</p>
</div></section>
<section class="band"><div class="wrap"><div class="raster raster-2">{karten}</div>
<p class="lead" style="margin-top:30px">Deine Branche ist nicht dabei? Die meisten Betriebe mit klarem Angebot und festem Einzugsgebiet passen. Frag einfach im <a href="/#kontakt">Erstgespräch</a>.</p>
</div></section>
</main>"""
    open(os.path.join(ROOT,"branchen.html"),"w",encoding="utf-8").write(
        kopf("Branchen: Neukundengewinnung für Handwerk und Dienstleister | "+MARKE,
             f"Wie wir für {len(BRANCHEN)} Branchen neue Kunden gewinnen: Handwerk wie Dachdecker, GaLaBau, SHK und Maler, dazu Praxen, Studios, Werkstätten und Makler.",
             burl, bld) + bbody + fuss())
    print(f"{len(BRANCHEN)} Branchenseiten und branchen.html geschrieben")
    for r in RATGEBER:
        open(os.path.join(ROOT,f"ratgeber-{r['slug']}.html"),"w",encoding="utf-8").write(ratgeberseite(r))
    rurl = f"{BASIS}/ratgeber.html"
    rkarten = "".join(f'<a class="karte" href="/ratgeber-{r["slug"]}.html" style="display:block;text-decoration:none;color:inherit">'
                      f'<h3>{e(r["titel"])}</h3><p>{e(r["besch"])}</p></a>' for r in RATGEBER)
    rld = json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":"Ratgeber","url":rurl,
      "hasPart":[{"@type":"Article","headline":r["titel"],"url":f"{BASIS}/ratgeber-{r['slug']}.html"} for r in RATGEBER]},
      ensure_ascii=False)
    open(os.path.join(ROOT,"ratgeber.html"),"w",encoding="utf-8").write(
        kopf("Ratgeber: Neukunden gewinnen für Handwerk und Dienstleister | "+MARKE,
             "Ehrliche Antworten auf die Fragen, die uns Betriebe stellen: Kunden gewinnen, Meta Ads, Google Ads, Leads kaufen, Google-Profil und Nachfassen.",
             rurl, rld) + f"""
<main>
<section class="hero"><div class="wrap">
  <span class="chip"><i></i>Ratgeber</span>
  <h1>Was wir Betrieben <em class="ak">erklären</em>.</h1>
  <p class="lead">Die Fragen, die in fast jedem Erstgespräch kommen, mit ehrlichen Antworten. Ohne Versprechen, die keiner halten kann.</p>
</div></section>
<section class="band"><div class="wrap"><div class="raster raster-2">{rkarten}</div></div></section>
</main>""" + fuss())
    print(f"{len(RATGEBER)} Ratgeber-Artikel und ratgeber.html geschrieben")

    eintraege = [(BASIS+"/","1.0"),(burl,"0.8"),(rurl,"0.8"),(url,"0.8"),(BASIS+"/impressum.html","0.2"),(BASIS+"/datenschutz.html","0.2")]
    eintraege += [(f"{BASIS}/neukunden-fuer-{b['slug']}.html","0.8") for b in BRANCHEN]
    eintraege += [(f"{BASIS}/ratgeber-{r['slug']}.html","0.8") for r in RATGEBER]
    eintraege += [(f"{BASIS}/{d}","0.7") for n,b,d in namen]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u,p in eintraege:
        sm += f"  <url><loc>{u}</loc><lastmod>{HEUTE}</lastmod><priority>{p}</priority></url>\n"
    sm += "</urlset>\n"
    open(os.path.join(ROOT,"sitemap.xml"),"w",encoding="utf-8").write(sm)
    print(f"sitemap.xml mit {len(eintraege)} Adressen")

    open(os.path.join(ROOT,"robots.txt"),"w",encoding="utf-8").write(
f"""User-agent: *
Allow: /
Disallow: /kontakt.php
Disallow: /anfragen.log

User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /
User-agent: Bingbot
Allow: /

Sitemap: {BASIS}/sitemap.xml
""")
    print("robots.txt geschrieben")

    staedte_liste = "\n".join(f"- [{n}]({BASIS}/{d}): Neukundengewinnung für Betriebe in {n}, {b}" for n,b,d in namen)
    ratgeber_liste = "\n".join(f"- [{r['titel']}]({BASIS}/ratgeber-{r['slug']}.html): {r['besch']}" for r in RATGEBER)
    branchen_liste = "\n".join(f"- [{b['name']}]({BASIS}/neukunden-fuer-{b['slug']}.html): {b['lead']}" for b in BRANCHEN)
    kontakt = f"- Telefon: {TEL}\n" if TEL else ""
    kontakt += f"- E-Mail: {MAIL}\n" if MAIL else ""
    open(os.path.join(ROOT,"llms.txt"),"w",encoding="utf-8").write(
f"""# {MARKE}

> {MARKE} ist ein Geschäftsbereich von {FIRMA} aus Hannover. Wir bauen für Handwerksbetriebe
> und Dienstleister die Strecke, über die neue Kundenanfragen hereinkommen: Anzeigen bei Meta
> und Google, ein kurzes Anfrageformular und ein fester Ablauf für die Nachverfolgung.

## Was wir machen
- Leadgenerierung über Meta Ads (Facebook, Instagram) und Google Ads
- Kampagnen immer auf ein festes regionales Einzugsgebiet ausgerichtet
- Anfrageformular und Nachfassprozess gehören dazu, nicht nur die Anzeige
- Zielgruppe: Betriebe mit klarem Angebot und freier Kapazität

## Kontakt
- Inhaber: Paul Niklas Fasterding
- Anschrift: {ORT['strasse']}, {ORT['plz']} {ORT['stadt']}, Deutschland
{kontakt}
## Seiten
- [Startseite]({BASIS}/): Angebot, Ablauf und Kontakt
- [Standorte]({BASIS}/standorte.html): alle Städte
- [Branchen]({BASIS}/branchen.html): wie wir je Branche vorgehen
- [Ratgeber]({BASIS}/ratgeber.html): Artikel zur Neukundengewinnung

## Ratgeber
{ratgeber_liste}

## Branchen
{branchen_liste}
- [Impressum]({BASIS}/impressum.html)
- [Datenschutzerklärung]({BASIS}/datenschutz.html)

## Standorte
{staedte_liste}

Stand: {HEUTE}
""")
    print("llms.txt geschrieben")

if __name__ == "__main__":
    main()
