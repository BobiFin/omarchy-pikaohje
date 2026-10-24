# Omarchy-pikaohjeen eteneminen

## Valmis
- Kotihakemiston agenttiohjeet sekä Omarchy-, Hyprland- ja teemaohjeet luettu.
- Nykyiset käyttäjäasetukset, Omarchyn Lua-oletukset ja Hyprlandin aktiiviset sidonnat tutkittu.
- GTK 4 ja Pythonin PyGObject ovat jo asennettuina; nykyinen teema on Retro 82.
- Toteutus käyttää vain lukevaa `hyprctl binds` -kyselyä. Asetuksia luetaan tekstinä, ei suoriteta Lua-koodina.
- Lukija, suomenkieliset selitykset, välitön haku, GTK-ikkuna ja päätteen lista/JSON toteutettu.
- Ensimmäinen koeajo: 225 aktiivista sidontaa, 55 luettua asetustiedostoa. Kaikille tämän koneen oletuskuvauksille löytyi suomennos.
- Ulkoasu tarkistettu kuvakaappauksesta Retro 82 -teemalla; järjestelmätiedostoja ei muutettu.
- 16 automaattista testiä läpäisty. Testit kattavat myös omat sidonnat ja varmuuskopioivan asentajan.
- Työpöytätesti läpäisty: ikkuna avautui, kirjoitettu haku suodatti 3/225 riviä, Enter ei suorittanut toimintoa ja Esc sulki ikkunan.
- Super + Ctrl + F1 todettu vapaaksi ja lisätty käyttäjän bindings.lua-tiedostoon.
- Alkuperäisen asetuksen varmuuskopio: `~/.config/hypr/bindings.lua.bak.pikaohje.20261024-165647-804365`.
- `hyprctl reload` onnistui ja `hyprctl configerrors` oli tyhjä. Sovellus näyttää oman uuden sidonnan (nyt 226 sidontaa).
- Hyprlandin sama exec-käynnistyskomento avasi ikkunan. Virtuaalinäppäimistön Super/Ctrl-emulaatio ei laukaissut yleistä sidontaa; fyysisen näppäimistön kokeesta pyydetty käyttäjän havainto.
- Suomenkielinen README ja palautusohje kirjoitettu.
- Viimeinen tarkistus: 16/16 testiä sekä Pythonin käännöstarkistus onnistuvat.
- JSON-haku palautti 3 kuvakaappausosumaa. Oma Super + Ctrl + F1 tunnistettiin käyttäjän bindings.lua-lähderiviltä.

## Jäljellä
- Committaa ja pushaa uuteen yksityiseen GitHub-repoon.

## Seuraava askel
Tarkista diff ja vie valmis toteutus yksityiseen GitHub-repoon. Käyttäjän fyysisen pikanäppäinkokeen havainto on vielä avoin; se ei estä ikkunan käyttöä suoralla käynnistyskomennolla.
