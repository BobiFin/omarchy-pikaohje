# Omarchy-pikaohje

Suomenkielinen, haettava pikanäppäinohje tämän koneen Omarchyyn. Ikkuna näyttää
Hyprlandin voimassa olevat sidonnat, niiden toimintojen selitykset ja
tunnistettujen asetusten lähdetiedostot. Hakutuloksista ei suoriteta komentoja.

## Avaa pikaohje

**Super + Ctrl + F1** avaa ikkunan. Super tarkoittaa Windows- tai ⌘-näppäintä.
**Esc** sulkee ikkunan heti, myös silloin kun hakukentässä on tekstiä.

Sovellusvalikosta ohje löytyy nimellä **Omarchy-pikaohje** tai hakusanalla
`pikaohje`. Oma kuvake yhdistää näppäimistön ja hakua kuvaavan suurennuslasin.

Voit avata sen myös päätteestä:

```bash
python3 ~/Work/omarchy-pikaohje/pikaohje.py
```

Kirjoita hakukenttään esimerkiksi `kuvakaappaus`, `ääni`, `työtila`, `super ctrl`
tai `screenshot`. Tulokset suodattuvat jokaisella muutoksella; Enteriä ei tarvita.
Haku kattaa suomenkielisen selityksen, alkuperäisen kuvauksen, näppäimet,
lähdetiedoston ja sidonnan alitilan. Kaikkien hakusanojen täytyy löytyä.
Kirjainkoolla tai ääkkösten pisteillä ei ole merkitystä.

Ikkunan **Päivitä** lukee sidonnat, lähdetiedot ja teeman uudelleen.
Jos ikkuna on jo auki, uusi käynnistys tuo saman ikkunan esiin.
Riveillä ei ole suoritustoimintoa: klikkaus tai Enter ei käynnistä kuvattua
sovellusta, lukitse konetta tai sulje muita ikkunoita.

## Tiedot ja ulkoasu

- Voimassa olevat sidonnat luetaan paikallisella `hyprctl binds` -kyselyllä.
  Siten mukana ovat myös käyttäjän omat sidonnat, Lua-silmukoissa muodostetut
  sidonnat, hiirisidonnat ja alitilat. Poistettuja oletussidontoja ei palauteta.
- Lähdeviitteitä varten luetaan `~/.config/hypr/**/*.lua`, Omarchyn
  `default/hypr/**/*.lua` ja nykyisen teeman Lua-tiedostot. Asetustekstiä
  **ei suoriteta**. Kirjaimellisten `o.bind`- ja `o.bind_toggle`-kutsujen
  lähdetiedosto ja rivinumero näytetään, kun ne voi yhdistää aktiiviseen sidontaan.
- Dynaamisten sidontojen tai muun kansion moduulien tarkkaa lähderiviä ei aina
  voi päätellä. Silloin lähteenä lukee ”Hyprland · aktiivinen sidonta”.
  Näppäin ja kuvaus tulevat silti käynnissä olevalta Hyprlandilta.
- Nykyisen Omarchy-version oletustoimintojen kuvaukset on suomennettu.
  Uudet, tuntemattomat kuvaukset ja käyttäjän omat selitykset säilyvät alkuperäisinä.
  Ilman kuvausta olevalle sidonnalle kerrotaan, että kuvaus puuttuu.
- Rivin lisätiedoissa näkyvät mahdollinen alitila, vapautettaessa toimiminen,
  toisto ja lukitusnäytöllä toimiminen. Alitilan sidonta toimii vain kyseisessä tilassa.
- Numerorivin XKB-koodit 10–19 esitetään numeroina. Muut `code:`-sidonnat
  jätetään koodimuotoon, jotta tuntemattomasta näppäinasettelusta ei arvata väärin.
- Värit luetaan `~/.local/state/omarchy/current/theme/colors.toml`-tiedostosta.
  Teeman vaihdon jälkeen paina Päivitä tai avaa ikkuna uudelleen.
  Ohjelma ei muuta työpöydän teemaa. Tällä koneella teema on Retro 82.

## Vaatimukset

Python 3.9+, GitHubiin viemistä lukuun ottamatta verkkoyhteyttä ei tarvita.
Ikkuna tarvitsee GTK 4.10+:n, PyGObjectin ja käynnissä olevan Hyprland-istunnon.
Kaikki ovat tällä koneella jo asennettuina. Projekti ei käytä pip-paketteja,
verkkopalveluita tai tekoälyrajapintoja eikä edellytä GitHub-kirjautumista käyttöön.

Päätetuloste toimii myös ilman GTK:ta, mutta tarvitsee Hyprland-istunnon:

```bash
python3 ~/Work/omarchy-pikaohje/pikaohje.py --list --query kuvakaappaus
python3 ~/Work/omarchy-pikaohje/pikaohje.py --json --query 'super ctrl'
```

## Asennus ja poisto

Asennus lisää pikanäppäimen, sovellusvalikon käynnistimen ja SVG-kuvakkeen.
Kloonaa projekti haluamaasi pysyvään kansioon ja aja sen asentaja:

```bash
cd ~/Work/omarchy-pikaohje
python3 install_shortcut.py
hyprctl reload
hyprctl configerrors
```

Asennus tarkistaa, onko **Super + Ctrl + F1** vapaa, ja lisää sen
`~/.config/hypr/bindings.lua`-tiedostoon. Se ei korvaa aiempaa sidontaa.
Ennen muutosta tehdään täysi varmuuskopio samaan kansioon nimellä
`bindings.lua.bak.pikaohje.<aikaleima>`. Saman asennuksen uusiminen ei muuta
tiedostoa eikä tee uusia kopioita. Jos projektin sijainti vaihtuu, asennettu
komentopolku on päivitettävä. Sovellusvalikon käynnistin kirjoitetaan tiedostoon
`~/.local/share/applications/fi.tomi.OmarchyPikaohje.desktop` ja kuvake tiedostoon
`~/.local/share/icons/hicolor/scalable/apps/fi.tomi.OmarchyPikaohje.svg`.
Asentaja päivittää nämä tiedostot myös uusinta-asennuksessa ja päivittää
sovellus- ja kuvakevälimuistit, jos niiden työkalut ovat saatavilla.

Poista asennus poistamalla vain nämä merkityt rivit `bindings.lua`-tiedostosta:

```lua
-- BEGIN omarchy-pikaohje
o.bind("SUPER + CTRL + F1", "Suomenkielinen pikanäppäinohje", "...")
-- END omarchy-pikaohje
```

Suorita sitten `hyprctl reload` ja `hyprctl configerrors`.
Poista lisäksi yllä mainitut `.desktop`- ja `.svg`-tiedostot, jos haluat poistaa
sovellusvalikon käynnistimen ja kuvakkeen.
Voit myös palauttaa varmuuskopion, jos sen jälkeen ei ole tehty muita muutoksia.
Omarchyn järjestelmätiedostoja ei muuteta asennuksen tai käytön yhteydessä.

## Testit

```bash
cd ~/Work/omarchy-pikaohje
python3 -m unittest discover -s tests -v
```

Testit käyttävät väliaikaisia asetuksia ja kattavat oletusten ja omien sidontojen
lukemisen, aktiivisten ylikirjoitusten huomioimisen, kommentit, Lua-koodin
suorittamatta jättämisen, haun, suomennokset, teeman sekä varmuuskopioivan
asentajan ristiriitatarkistukset. Ne eivät muuta koneen asetuksia.

Oikeassa Hyprland-istunnossa ajettava käyttöliittymätesti:

```bash
python3 tests/gui_smoke.py
```

Sulje mahdollinen aiempi pikaohjeikkuna ensin. Testi avaa ikkunan, kohdistaa
sen, kirjoittaa hakusanan `kuvakaappaus`, tarkistaa näkyvät rivit, painaa Enteriä
ja sulkee ikkunan oikealla Esc-painalluksella. Se käyttää koneen valmista
`wtype`-työkalua, joten älä vaihda aktiivista ikkunaa testin muutaman sekunnin
aikana. Testin Hyprland-dispatch kohdistaa vain testattavan ikkunan;
varsinainen pikaohjesovellus ei dispatchaa näytettyjä toimintoja.

Käyttöliittymätesti ei emuloi yleistä avaamispikanäppäintä: wtypen
muokkausnäppäimet eivät tässä istunnossa laukaise Hyprlandin yleisiä sidontoja.
Pikanäppäimen rekisteröityminen ja sen käynnistyskomento tarkistetaan erikseen.

## Lähteet

- [Omarchyn pikanäppäimet](https://omarchy.org/manual/hotkeys/)
- [Hyprlandin Lua-sidonnat](https://wiki.hypr.land/Configuring/Basics/Binds/)
- [Hyprlandin hyprctl](https://wiki.hypr.land/configuring/core/advanced-configuration/using-hyprctl/)
- [GTK 4 SearchEntry](https://docs.gtk.org/gtk4/class.SearchEntry.html)
