# Aurora Noel 0.5

Reaaliaikainen talvinen joulukortti. Python 3.12 x64 ja OpenGL 3.3 Core.
Kuvassa on 90 sekunnin kamerakierros. Lumi, revontulet, valot ja soitto jatkuvat kierrosrajan yli.

## Käynnistys Linuxissa

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python main.py --window

Käynnistys ilman valitsimia avaa koko näytön. Valitsimet --low ja --mute voi yhdistää.
L vaihtaa kevyen tilan, F11 ikkunatilan ja M musiikin. Välilyönti pysäyttää kuvan, Esc lopettaa.
L ja F11 luovat grafiikan uudelleen, mikä vie hetkisen.

## Windows

Asenna 64-bittinen Python 3.12 py-käynnistimineen. Avaa build-windows.bat, joka asentaa riippuvuudet
paikalliseen virtuaaliympäristöön ja tekee dist-kansioon HyvaaJoulua.exe-tiedoston.
Lopullinen käyttäjä tarvitsee vain exe-tiedoston. Tämä on natiivi vaihtoehto mukana toimitetulle
Linuxissa Windowsin PyInstaller-käynnistimestä ja Windowsin Python-paketeista kootulle testiversiolle.
Windowsin omaa ajotestiä ei ole tehty. Ohjelmaa ei ole digitaalisesti allekirjoitettu.

## Muokkaaminen

- artwork.py piirtää neulaset, kyltin ja kirjaimet. Vaihda halutessasi allekirjoitus,
  aja python artwork.py ja paketoi uudelleen. Playfair Display, SIL OFL, tekijät assets/OFL.txt.
- Musiikki on assets/carol.mp3. Käytä jakelussa vain musiikkia, jonka saat jakaa ohjelman ja videon mukana.
- geometry.py sisältää kuusen, koristeet ja heijastusten staattisen ympäristökartan.
  Varjostimet ovat shaders.py-tiedostossa. Lasin taittuminen arvioidaan ruudulle jo piirretystä
  taustasta. Pallot eivät peilaa toisiaan reaaliaikaisesti. Taustalla käytetään teksturoituja oksia, joulukuusessa kolmiulotteisia versoja. Latvatähti ja kyltti kääntyvät katselijaa kohti.
- main.py sisältää kameran ja renderöintivaiheet. Tavoite on 60 fps. Kevyt tila laskee
  sisäisen leveyden enintään 1280 pikseliin ja vähentää geometriaa, hiutaleita ja hehkua.
- Linuxin EGL-esikatselu ilman ikkunaa onnistuu komennolla python main.py --render 0 22 45 67.
  Komento python preview.py vie 8 sekunnin MP4:n yläkansioon FFmpegillä. Esikatselussa aika kulkee 2,5-kertaisella nopeudella.

Aja komennot tästä hakemistosta. Kaikki käytössä tarvittavat kuvat ja musiikki ovat valmiina assets-kansiossa.

## 0.2 – Talviyö

Taustametsä koostuu kuudesta erilaisesta kolmiulotteisesta kuusimallista.
Metsän varjot lasketaan puiden paikoista ja havujen pintaan jäävä lumi
erottuu viileässä kuunvalossa. Keskellä oleva joulukuusi pysyy lumettomana.
Kamera lähestyy kuusta 15 sekuntia, viipyy 4 sekuntia ja palaa takaisin
15 sekunnin aikana. Lähestymisten väliin jää 11 sekuntia laajaa kuvaa.
Kameran asetukset siirtyivät versiossa 0.4 camera.py-tiedostoon.

## 0.3 – Havut ja syväterävyys

Kuusessa on 4 625 versoa, yhteensä 1 697 375 erillistä kolmiomaista neulasta.
L-näppäimen kevyessä tilassa vastaavat luvut ovat 3 205 ja 519 210.
Instansoidun verson muodostaa geometry.py:n needle_sprays. Runko, sivuoksat
ja niiden ympärille kiertyvät neulaset piirretään samassa vaiheessa.
Valaistuksessa huomioidaan kunkin verson lähin kuusen valo. Tarkassa tilassa
käytetään laitteiston salliessa 4x MSAA:ta, yli 1920 pikselin leveydessä 2x.
Taustametsän lumi on nyt teksturoitujen havujen pinnalla.

Syväterävyys lasketaan syvyystekstuurista ennen etualan kuusta.
Säädä taustan pehmeyttä shaders.py:n LENS-osan radius-rivillä.
Luvut .005 ja .004 määräävät peruspehmennyksen sekä lähikuvan lisäpehmennyksen.
Kerroin farBlur aloittaa pehmennyksen 2,1 yksikköä kuusen rungon takaa.
Teksti, etualan koristeet ja kuusen oksat säilyvät terävinä.

## 0.4 – Vapaa kamera

C vaihtaa automaattikierrosta vapaan kameran tilaan ja takaisin.
Näkymä alkaa nykyisestä kuvakulmasta, ja joulutervehdys häipyy pois tutkimisen ajaksi.
Liiku WASD:llä katsesuunnan vaakatasossa ja katsele hiirellä. Q laskee ja E nostaa kameraa.
Vasen Ctrl hidastaa lähityöskentelyä, vasen Shift nopeuttaa. Välilyönti pysäyttää
maiseman liikkeen, mutta omalla kameralla pääsee tutkimaan pysäytettyä kuvaa.
C tai Esc vapauttaa hiiren ja palauttaa kameran 2,4 sekunnissa automaattikierrolle.
Esc sulkee ohjelman automaattitilassa. Ikkunan menettäessä kohdistuksen hiiri vapautuu.
Napsauta ikkunaa jatkaaksesi. F3 näyttää kuvausnopeuden, arvioidun kuva-ajan,
sisäisen resoluution, laatutason, neulasmäärän, etäisyyden rungosta ja korkeuden.

Kameran asetukset ovat camera.py-tiedostossa. Ulkoraja on 13,5 m ja korkeus
0,38–7,3 m. Sisäraja seuraa kuusen kartiota likimääräisesti. Se ei sisällä
yksittäisten oksien törmäystestiä. Testit voi ajaa komennolla python test_camera.py.

## 0.4.1 – Windows

Kameramatriisit lasketaan NumPylla. PyGLM-riippuvuus on poistettu.
Aiemman 0.4-version päivitykseen riittävät main.py, requirements.txt ja build-windows.bat.
Käynnistä build-windows.bat uudelleen, jos rakennat Windows-ohjelman itse.

## 0.5 – Carol ja videotallennus

Windows-kortti toistaa assets/carol.mp3:n silmukassa. Videolla se soi kerran.
Käynnistä ALPHATAURIlla projektin juuressa aktiivisesta virtuaaliympäristöstä
bash render4k.sh. Skripti estää lepotilan. Tarvitset FFmpegin ja ffproben.
Pythonin render4k.py toimii suoraan myös ilman systemdiä.
Näyttökortti piirtää kohtauksen OpenGL:llä, FFmpeg pakkaa H.264-videon NVIDIA NVENCillä.
Jos enkooderi ei ole käytettävissä, siirrä mahdollinen .partial.mp4 pois ja
käytä komentoa bash render4k.sh --cpu. Tämä vaihtaa videon pakkaajaksi libx264:n.
Testaa lyhyesti komennolla bash render4k.sh --frames 120.
Lisävalinta --hd tuottaa pienemmän 1080p60-videon.
Valmis tiedosto Aurora-Noel-4K60.mp4 siirretään palvelimelle vasta, kun
skripti on vahvistanut kuvamäärän, koon ja ääniraidan keston.
