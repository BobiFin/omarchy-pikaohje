"""Omarchyn toimintojen suomenkieliset selitykset."""
import re

TRANSLATIONS = {
    "Activity": "Järjestelmän toiminta", "Agent": "Avaa tekoälyagentti",
    "Apps menu": "Sovellusvalikko", "Audio": "Ääniasetukset",
    "Background switcher": "Vaihda taustakuvaa", "Bluetooth": "Bluetooth-asetukset",
    "Brightness down": "Vähennä näytön kirkkautta", "Brightness up": "Lisää näytön kirkkautta",
    "Brightness maximum": "Näytön kirkkaus suurimmaksi", "Brightness minimum": "Näytön kirkkaus pienimmäksi",
    "Browser": "Avaa selain", "Browser (private)": "Avaa yksityinen selainikkuna",
    "Calculator": "Laskin", "Calendar": "Kalenteri", "Capture menu": "Kuvakaappausvalikko",
    "ChatGPT": "Avaa ChatGPT", "Clear reminders": "Poista muistutukset",
    "Clipboard manager": "Leikepöydän historia", "Close all windows": "Sulje kaikki ikkunat",
    "Close window": "Sulje ikkuna", "Color picker": "Poimi väri näytöltä",
    "Disable touchpad": "Poista kosketuslevy käytöstä", "Enable touchpad": "Ota kosketuslevy käyttöön",
    "Dismiss all notifications": "Sulje kaikki ilmoitukset", "Dismiss last notification": "Sulje viimeisin ilmoitus",
    "Display": "Näyttöasetukset", "Docker": "Avaa Docker-hallinta", "Editor": "Avaa tekstieditori",
    "Eject media": "Poista siirrettävä media", "Email": "Avaa sähköposti", "Emojis": "Emojivalitsin",
    "Extract text (OCR) from screenshot": "Tunnista teksti kuvakaappauksesta (OCR)",
    "File manager": "Avaa tiedostonhallinta", "File manager (cwd)": "Avaa nykyinen kansio tiedostonhallinnassa",
    "Focus on above window": "Siirry ylempään ikkunaan", "Focus on below window": "Siirry alempaan ikkunaan",
    "Focus on left window": "Siirry vasempaan ikkunaan", "Focus on right window": "Siirry oikeaan ikkunaan",
    "Focus on next monitor": "Siirry seuraavaan näyttöön", "Focus on previous monitor": "Siirry edelliseen näyttöön",
    "Focus on next window": "Siirry seuraavaan ikkunaan", "Focus on previous window": "Siirry edelliseen ikkunaan",
    "Former workspace": "Palaa viimeksi käytettyyn työtilaan", "Full screen": "Koko näyttö",
    "Full width": "Ikkuna koko leveydelle", "Google Maps": "Avaa Google Maps",
    "Google Messages": "Avaa Google Messages", "Google Photos": "Avaa Google Kuvat",
    "Grok": "Avaa Grok", "Hardware menu": "Laitevalikko", "Herdr": "Avaa Herdr",
    "Herdr keybindings": "Herdrin pikanäppäimet", "Invoke last notification": "Avaa viimeisimmän ilmoituksen toiminto",
    "Keybindings": "Omarchyn pikanäppäimet", "Keyboard backlight cycle": "Vaihda näppäimistön taustavalon tasoa",
    "Keyboard brightness down": "Vähennä näppäimistön taustavaloa",
    "Keyboard brightness up": "Lisää näppäimistön taustavaloa", "Lock system": "Lukitse kone",
    "Make webcam overlay larger": "Suurenna verkkokamerakuvaa", "Make webcam overlay smaller": "Pienennä verkkokamerakuvaa",
    "Monitor scaling down": "Pienennä näytön skaalausta", "Monitor scaling up": "Suurenna näytön skaalausta",
    "Move active window out of group": "Irrota aktiivinen ikkuna ryhmästä",
    "Move grouped window focus left": "Siirry ryhmän vasempaan ikkunaan",
    "Move grouped window focus right": "Siirry ryhmän oikeaan ikkunaan",
    "Move window": "Siirrä ikkunaa hiirellä", "Move window to scratchpad": "Siirrä ikkuna piilotyötilaan",
    "Music": "Avaa musiikkisovellus", "Music TUI": "Avaa päätteen musiikkisoitin",
    "Mute": "Vaimenna ääni tai palauta se", "Mute microphone": "Vaimenna mikrofoni tai palauta se",
    "Network": "Verkkoasetukset", "New email": "Kirjoita uusi sähköposti",
    "Next track": "Seuraava kappale", "Previous track": "Edellinen kappale",
    "Next window in group": "Seuraava ikkuna ryhmässä", "Previous window in group": "Edellinen ikkuna ryhmässä",
    "Next workspace": "Seuraava työtila", "Previous workspace": "Edellinen työtila",
    "Obsidian": "Avaa Obsidian", "Omarchy menu": "Omarchy-valikko", "Omawrite": "Avaa Omawrite",
    "Open notification history": "Avaa ilmoitushistoria", "Passwords": "Avaa salasananhallinta",
    "Pause": "Keskeytä tai jatka toistoa", "Play": "Aloita tai keskeytä toisto",
    "Pop window out (float & pin)": "Kelluta ja kiinnitä ikkuna kaikkiin työtiloihin",
    "Power": "Virranhallinta", "Power menu": "Virranhallintavalikko",
    "Pseudo window": "Vaihda ikkunan näennäistä kokoa", "Reset zoom": "Palauta suurennus",
    "Resize window": "Muuta ikkunan kokoa hiirellä", "Restore window width": "Palauta ikkunan leveys",
    "Reveal active window on top": "Nosta aktiivinen ikkuna päällimmäiseksi",
    "Save window width": "Tallenna ikkunan leveys", "Screenrecording": "Näytön videotallennus",
    "Screenshot": "Ota kuvakaappaus", "Scroll active workspace backward": "Selaa aktiivista työtilaa taaksepäin",
    "Scroll active workspace forward": "Selaa aktiivista työtilaa eteenpäin", "Set reminder": "Aseta muistutus",
    "Share": "Jaa tiedosto tai kuvakaappaus", "Show battery remaining": "Näytä akun jäljellä oleva varaus",
    "Show reminders": "Näytä muistutukset", "Show time": "Näytä kellonaika", "Signal": "Avaa Signal",
    "Swap window down": "Vaihda paikkaa alemman ikkunan kanssa", "Swap window up": "Vaihda paikkaa ylemmän ikkunan kanssa",
    "Swap window to the left": "Vaihda paikkaa vasemman ikkunan kanssa",
    "Swap window to the right": "Vaihda paikkaa oikean ikkunan kanssa",
    "Switch audio output": "Vaihda äänentoistolaitetta", "Switch media source": "Vaihda medialähdettä",
    "System menu": "Järjestelmävalikko", "Terminal": "Avaa pääte", "Theme menu": "Vaihda teemaa",
    "Tiled full screen": "Laatoitettu koko näyttö", "Tmux": "Avaa Tmux", "Tmux keybindings": "Tmuxin pikanäppäimet",
    "Toggle laptop display": "Kytke kannettavan näyttö päälle tai pois",
    "Toggle laptop display mirroring": "Kytke näytön peilaus päälle tai pois",
    "Toggle locking on idle": "Kytke automaattilukitus päälle tai pois", "Toggle menu": "Asetusten pikavalikko",
    "Toggle nightlight": "Kytke yövalo päälle tai pois", "Toggle scratchpad": "Näytä tai piilota piilotyötila",
    "Toggle silencing notifications": "Kytke älä häiritse -tila päälle tai pois",
    "Toggle single-window square aspect": "Vaihda yksittäisen ikkunan neliömuotoa",
    "Toggle top bar": "Näytä tai piilota yläpalkki", "Toggle touchpad": "Kytke kosketuslevy päälle tai pois",
    "Toggle weather": "Näytä säätiedot", "Toggle window floating/tiling": "Vaihda ikkunan kellutus ja laatoitus",
    "Toggle window gaps": "Näytä tai piilota ikkunoiden välit", "Toggle window grouping": "Kytke ikkunaryhmittely päälle tai pois",
    "Toggle window split": "Vaihda ikkunajaon suuntaa", "Toggle window transparency": "Vaihda ikkunan läpinäkyvyyttä",
    "Toggle workspace layout": "Vaihda työtilan asettelua", "Transcode": "Muunna mediatiedoston muotoa",
    "Universal copy": "Kopioi", "Universal cut": "Leikkaa", "Universal paste": "Liitä",
    "Volume down": "Hiljennä ääntä", "Volume up": "Voimista ääntä", "WhatsApp": "Avaa WhatsApp",
    "X": "Avaa X", "X Post": "Kirjoita julkaisu X:ään", "YouTube": "Avaa YouTube", "Zoom in": "Suurenna näkymää",
    "Stop dictation (push-to-talk)": "Lopeta sanelu (pidä painettuna)",
    "Start dictation (push-to-talk)": "Aloita sanelu (pidä painettuna)",
}


def translate(description):
    if description in TRANSLATIONS:
        return TRANSLATIONS[description]
    for pattern, template in (
        (r"Switch to workspace (\d+)", "Siirry työtilaan {}"),
        (r"Move window to workspace (\d+)", "Siirrä ikkuna työtilaan {}"),
        (r"Move window silently to workspace (\d+)", "Siirrä ikkuna työtilaan {} vaihtamatta työtilaa"),
        (r"Switch to group window (\d+)", "Siirry ryhmän ikkunaan {}"),
        (r"Bar panel (\d+)", "Avaa yläpalkin paneeli {}"),
    ):
        match = re.fullmatch(pattern, description)
        if match:
            return template.format(match[1])
    if description.endswith(" precise"):
        base = description.removesuffix(" precise")
        if base in TRANSLATIONS:
            return TRANSLATIONS[base] + " pienin askelin"
    match = re.fullmatch(r"(Expand|Shrink) window (left|up|down|right)( a little| a lot)?", description)
    if match:
        verb = "Laajenna" if match[1] == "Expand" else "Pienennä"
        direction = {"left": "vasemmalle", "right": "oikealle", "up": "ylöspäin", "down": "alaspäin"}[match[2]]
        amount = {None: "", " a little": " vähän", " a lot": " paljon"}[match[3]]
        return f"{verb} ikkunaa {direction}{amount}"
    match = re.fullmatch(r"Move (workspace to (left|right|up|down) monitor|window to group on (left|right|top|bottom))", description)
    if match:
        direction = {"left": "vasempaan", "right": "oikeaan", "up": "ylempään", "top": "ylempään", "down": "alempaan", "bottom": "alempaan"}[match[2] or match[3]]
        return (f"Siirrä työtila {direction} näyttöön" if match[2]
                else f"Siirrä ikkuna {direction} ryhmään")
    return description or "Toiminto ilman kuvausta"
