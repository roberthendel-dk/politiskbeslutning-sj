---
title: Dokumentation til Politiske afstemninger
---

# Dokumentation til Politiske afstemninger

[Åbn Politiske afstemninger](index.html)

Hele appen er én fil, `index.html`, som åbnes i en browser og virker offline. Intet bliver sendt til en server.

## Sådan bruges den
1. Vælg møde og antal medlemmer, eller hent en gemt forsamling.
2. Skriv partier og stemmer i "Hurtig udfyldning", og tryk "Anvend".
3. Skriv overskrift og kilde, og vælg visning: Afstemning, Partier, Begge eller Pladser.
4. Vælg "Kopiér embed-kode", eller gem som SVG, PNG, PDF eller HTML. "Gem projekt" gemmer en fil, der kan åbnes igen.

"Vis et eksempel" viser en færdig, opdigtet grafik.

## Hurtig udfyldning
Én instruktion pr. linje. Numrene er dem, der står i grafikken lige nu.

| Skriv | Betydning |
|---|---|
| `2-9 = S` | Plads 2 til 9 er Socialdemokratiet |
| `2-9, 12, 16 = S` | Også plads 12 og 16 |
| `1-17 = For` | Plads 1 til 17 stemte for |
| `S, SF = Imod` | Alle fra de to partier stemte imod |
| `Plads 5 = For` | En undtagelse. En plads slår altid et parti |
| `4 = Fornavn Efternavn (RV)` | Navn og parti |

- Stemmerne er For, Imod, Undlod, Fraværende, Inhabil, Deltog ikke og Ikke registreret.
- Kolonner fra Excel kan sættes direkte ind: pladsnummer, navn og eventuelt parti. Uden partikolonne beholder pladsen sit parti.
- Er der fejl i én linje, bliver intet anvendt. Fortryd ophæver hele udfyldningen.
- Fraværende, Inhabil og Deltog ikke bevares, når et helt parti får en stemme.
- Løsgængere (UP) er ikke en gruppe. Skriv deres pladsnumre.
- Bogstaver læses som forkortelser (S, SF, K). Vælg listebogstaver, hvis din liste bruger A, F og C.

## Ret enkelte pladser
Klik på et medlem for at rette navn, parti og stemme. Hold Ctrl/⌘ eller Skift nede, eller tryk "Vælg flere", for at rette flere samlet. Med knapperne over grafikken vælger du en stemme og klikker derefter på dem, der stemte sådan.

## Faner
Med faner kan én grafik vise, hvordan den samme forsamling stemte i op til otte sager. Faner er valgfri: Uden dem er grafikken som altid.

- Tryk "+ Tilføj fane" over grafikken. Vælg en ny sag med de samme medlemmer eller en kopi med stemmer. Overskriften flytter op over fanerne.
- **Hører til fanen:** overskrift, forklaring, visning, stemmer, resultat og kilde.
- **Fælles for alle faner:** navne, partier, antal, opstilling, kommune og udseende. Skifter et medlem parti mellem to sager, så lav to grafikker.
- Dobbeltklik på navnet for at omdøbe. ⋯ kan flytte og slette fanen. Læseren ser fanen længst til venstre først.
- En afstemning uden stemmer kommer ikke med ud. Er kun én fane klar, er der ingen fanelinje.
- "Prøv fanerne" viser, hvad læseren får. Sletter du den næstsidste fane, er det én almindelig grafik igen.
- Standardkoden, "tilpasser sig skærmen" og den interaktive har fanerne med. Det samme har "Gem HTML". SVG, PNG og PDF er kun den fane, du ser.
- Højden er sat efter den højeste fane, så der kan være lidt luft under de andre.

## Forsamlinger
"Gem som forsamling" husker antal, opstilling, partier og navne, men ikke stemmer og tekster. Hver grafik har sin egen kopi. Skifter et medlem parti, så ret forsamlingen og gem den igen. Gamle projekter ændrer sig ikke.

Forsamlinger, logoer og det seneste arbejde ligger kun i browseren på den computer, du bruger. De forsvinder, hvis browserens data slettes. Projektfilen er sikkerhedskopien: Åbn den, og gem forsamlingen igen.

## Kommune og logo
Vælg Næstved, Faxe, Vordingborg, Slagelse eller Sorø. Navnet vises i midten med logoet over sig, og begge kan slås til og fra. Logoet kan også stå øverst til højre. Er der ikke plads til det i midten, fx i en lille halvcirkel, flytter det selv op i hjørnet. Logoerne følger ikke med, fordi de er beskyttet. Vælg logofilen (SVG, PNG eller JPG) én gang pr. kommune, så husker browseren den. Den ligger også i projektfilen og i de grafikker, hvor logoet vises. Læg derfor ikke projektfiler med logo i dette offentlige repo.

## Møde
| Møde | I midten |
|---|---|
| Byråd | Borgmesteren |
| Økonomiudvalg | Borgmesteren, som også er formand |
| Andet udvalg | Formanden |

Er salen tom, starter byrådet med 31 medlemmer og udvalgene med 7. Ret tallet, så det passer. Titlen kan ændres under "Opstilling".

## Opstilling
Cirkel, oval, halvcirkel eller hestesko med 3 til 59 medlemmer. Antallet er altid ulige og inklusive formanden, som sidder øverst i midten med lige mange på hver side. Nummer 1 er øverst, og numrene løber med eller mod uret. Skifter du retning, flytter ingen sig. Gør du forsamlingen mindre, vælger du selv, hvem der skal ud.

## Resultat
"Beregn" bruger simpelt flertal: flere for end imod. Mangler der stemmer, som kan ændre udfaldet, skriver grafikken, at afstemningen ikke er færdigregistreret. Kræver sagen et andet flertal, så vælg selv resultatet.

Oplyser referatet kun tallene, så sæt flueben ved "Kun stemmetallene er kendt". Cirklerne bliver neutrale, og grafikken skriver, at det ikke er oplyst, hvem der stemte hvad.

Bjælken følger salen: Sidder For mest til højre og Imod mest til venstre, står de også sådan i bjælken og i teksten under den. Sidder de blandet, står For først. 

Er der valgt en kommune, står kun dens navn og udfaldet i midten, fordi stemmetallene står under grafikken. Vælg "Stemmetal og antal medlemmer" under "Udseende" for at få tallene i midten. De står altid som for-imod. Uden kommune eller farveforklaring vises tallene altid.

## Partier og egne lister
De 11 partier og UP følger med. Under "Partier og lister" kan du tilføje lokallister og rette en farve. Partier og mandater under grafikken er slået fra og kan slås til under "Udseende". De vises altid, når cirklerne er for små til forkortelserne, fx ved mange medlemmer på en telefon.

## Navne
Før musen over et sæde for at se navn og parti, fx "Fornavn Efternavn (S)". Navne kommer kun med til læseren, når du sætter flueben ved "Vis navne for læseren", enten under "For læseren" eller dér, hvor du kopierer embed-koden. Den interaktive udgave viser navnet med det samme og også ved tryk på en telefon. I de andre udgaver viser browseren navnet efter et øjeblik, og kun med mus. Ellers ligger de heller ikke i koden. Projektfilen indeholder dem altid.

## Embed-koder
| Type | Brug |
|---|---|
| Kun den viste grafik, iframe | Standard. Uden scripts. Er pladsen under 600 pixel, vises den smalle udgave |
| Tilpasser sig skærmen | Er pladsen under 600 pixel, vises den smalle udgave. Ren HTML og SVG uden script. Fjerner CMS'et `<style>`, vises den brede udgave altid |
| Kun den viste grafik, ren SVG | Uden iframe. Kræver, at CMS'et tillader SVG |
| Kun den viste grafik, iframe uden mobiludgave | Reserve, hvis standardkoden ikke vises rigtigt i CMS'et. Skaleres ned på telefoner, så teksten bliver lille |
| Interaktiv | Læseren kan trykke på medlemmer og farveforklaring og skifte visning. Kræver, at CMS'et tillader iframe med scripts |

"Gem HTML" gemmer den interaktive udgave som en selvstændig side.

## Begrænsninger
- Kræver en browser fra 2023 eller nyere.
- PDF bruger standardskriften Helvetica uden at indlejre den. Logoet er et billede i PDF, resten er vektorer.
- Er embed-koden med logo for lang til CMS'et, så brug en mindre logofil, eller slå logoet fra.

## Ret i koden
`VERSION`, `KREDIT` og `FONT` står øverst i scriptet, partierne i `PARTIER`, stemmerne i `STEMMER`, møderne i `MOEDER`, kommunerne i `KOMMUNER` og målene i `FORM`.

## Test
`python3 tests/test.py` kræver Python-pakken `playwright` og Chrome.
