# EV punjači u Srbiji

Projekat rađen na Matematičkom fakultetu, Univerziteta u Beogradu, na stručnom kursu "Razvoj aplikacija u oblaku (AWS)",
u saradnji sa kompanijom Rivian & Volkswagen Group Technologies.

Web aplikacija koja na interaktivnoj mapi prikazuje punjače za električna vozila u Srbiji. Podaci se
preuzimaju sa javnog servisa [Open Charge Map](https://openchargemap.org) (OCM), čuvaju u sopstvenoj bazi i
prikazuju na mapi. Korisnik upiše naziv grada i vidi samo punjače iz tog grada, a klikom na marker dobija
osnovne podatke o punjaču.

Aplikacija je napravljena kao serverless aplikacija za AWS (Lambda, API Gateway, DynamoDB, S3, EventBridge),
ali se **pokreće lokalno**, na emulatoru [MiniStack](https://github.com/ministackorg/ministack) u Docker-u.
Pravi AWS nalog nije potreban.

## Šta aplikacija radi

- **Pretraga po gradu.** Naziv se prepoznaje bez obzira na velika i mala slova, višak razmaka, latinicu i
  ćirilicu (`Beograd`, `  BEOGRAD `, `Београд` i `Belgrade` daju iste rezultate).
- **Mapa.** Punjači su markeri na mapi Srbije. Klikom na marker otvara se prozorčić sa nazivom, adresom,
  gradom i poštanskim brojem, brojem priključaka, informacijom da li je punjač verifikovan i ID-jem. Podatak
  koji nedostaje piše se kao „N/A“.
- **Broj rezultata.** Zelena oznaka na dnu mape piše koliko je punjača pronađeno, a crvena javlja da ih nema.
- **Ažurni podaci.** Podaci se sami osvežavaju na svakih 30 minuta. Korisnik ne čeka preuzimanje, jer vidi
  podatke koji su već sačuvani.
- **Izvor podataka** je naveden u dnu stranice, sa linkom ka Open Charge Map.

Dodatne funkcionalnosti:

- **Cela Srbija:** prazno polje za pretragu prikazuje sve punjače.
- **Bolji grad:** ako OCM nema naziv grada za punjač, grad se određuje iz njegovih koordinata (najbliži
  veći grad, videti `functions/cities.py`).
- **Ručno osvežavanje:** dugme „Osveži podatke“ odmah preuzima najnovije podatke sa OCM-a, ne čekajući
  sledeće automatsko osvežavanje.

## Kako radi

1. **Preuzimanje podataka.** EventBridge pravilo na svakih 30 minuta pokreće Lambdu `syncChargers`. Ona
   preuzima sve punjače u Srbiji sa OCM API-ja (ključ čita iz promenljive okruženja) i upisuje ih u
   DynamoDB tabelu. Isto može da se pokrene ručno, dugmetom na stranici ili komandom.
2. **Čuvanje.** Tabela `chargers-local` ima ključ `chargerId`, a indeks `TownIndex` po polju `town`. Od svakog
   punjača čuvaju se samo polja koja stranica prikazuje. Polja koja nedostaju se izostavljaju.
3. **Sređivanje gradova.** Podatke na OCM unose korisnici, pa se isti grad piše na više načina. Zato se
   naziv grada pre upisa svodi na jedan oblik (mala slova, latinica, bez kvačica, bez reči poput
   „Municipality“). Isto se radi i sa tekstom koji korisnik upiše u pretragu, pa se oba uvek poklope.
4. **Čitanje.** Stranica poziva API Gateway, koji pokreće Lambdu `getChargers`. Ona iz tabele čita punjače
   traženog grada preko indeksa, ili sve punjače ako grad nije unet.
5. **Prikaz.** Stranica je statična (HTML, CSS, JavaScript) i nalazi se u S3 bucket-u. Punjače crta na mapi
   (Leaflet, OpenStreetMap).

### API

| Metoda i putanja | Šta radi |
|---|---|
| `GET /chargers?town=<grad>` | Vraća `{"count": N, "chargers": [...]}` za grad. Bez `town` vraća sve punjače. |
| `POST /refresh` | Odmah preuzima podatke sa OCM-a i upisuje ih u tabelu. Vraća `{"written": N}`. |

## Lokalno pokretanje - kako radi

Ceo AWS se emulira lokalno, u Docker kontejnerima, pa na računaru ne treba ništa da se instalira osim Docker-a.

- **MiniStack** (`localhost:4566`) je emulator AWS servisa. Lambda, DynamoDB, S3, API Gateway i EventBridge
  rade kao u oblaku, ali na vašem računaru.
- **StackDeck** (`localhost:4577`) je web konzola koja liči na AWS Console. U njoj se vide tabela, Lambde,
  bucket i logovi.
- **node kontejner** pokreće alate (`npm`, `serverless`). Skripte u `bin/` ga pozivaju, pa Node ne mora da
  bude instaliran.
- **Serverless Framework** (v3) čita `serverless.yml` i pravi sve resurse. Plugin `serverless-localstack`
  usmerava te pozive na MiniStack umesto na pravi AWS.

Ceo posao radi skripta `start.sh`, koja redom: pokreće MiniStack i StackDeck, instalira npm pakete (samo ako
već nisu instalirani), radi deploy, pokreće prvo preuzimanje podataka, uzima adresu API-ja i šalje stranicu
u S3. Na kraju ispisuje adresu stranice.

## Sadržaj repozitorijuma

```
├── bin/                    pomoćne skripte: node, npm i sls se pokreću u Docker-u
├── functions/              kod Lambda funkcija (Python)
│   ├── sync_chargers.py    preuzima punjače sa OCM-a i upisuje ih u tabelu (raspored i ručno osvežavanje)
│   ├── get_chargers.py     vraća punjače iz tabele (po gradu ili sve)
│   ├── towns.py            sređivanje naziva gradova
│   ├── cities.py           spisak većih gradova sa koordinatama
│   ├── db.py               veza sa DynamoDB tabelom
│   └── responses.py        oblik HTTP odgovora
├── scripts/
│   └── upload-web.js       postavlja web/ u S3 bucket (npm run upload)
├── web/                    web stranica
│   ├── index.html
│   ├── app.js
│   └── style.css
├── serverless.yml          opis svega što se deployuje: Lambde, tabela, bucket, dozvole
├── docker-compose.yml      MiniStack (localhost:4566) i StackDeck (localhost:4577)
├── package.json            Serverless Framework i npm skripte
├── start.sh                pokreće sve, od nule do stranice u browseru
├── stop.sh                 gasi MiniStack i StackDeck
```

## Šta je potrebno

- **Docker** i **Docker Compose** v2 (`docker compose version` treba da radi)
  - macOS / Windows: [Docker Desktop](https://www.docker.com/products/docker-desktop/)
  - Linux: Docker Engine i paket `docker-compose-plugin`
- **npm** (Serverless Framework i drugi paketi se instaliraju njime). Pokreće se u Docker kontejneru preko
  `bin/npm`, pa ga ne morate instalirati na računaru.
- **bash** za skripte `start.sh` i `stop.sh` (na Windows-u WSL ili Git Bash)
- **Chrome ili Firefox**. Adrese tipa `*.localhost` (API) Safari ne otvara.
- **OCM API ključ** (besplatan, vidi dole)

Node.js, Python, AWS CLI i AWS nalog **ne trebaju**: sve radi u kontejnerima.

## Pokretanje

1. **Napravite OCM API ključ i upišite ga u `.env`** (radi se samo jednom):

   1. Registrujte se na https://openchargemap.org (gore desno *Sign In*).
   2. *My Profile* → *My Apps* → *Register an application*, i kopirajte ključ.
   3. Napravite `.env` fajl i u njega dodate:

      ```sh
      OCM_API_KEY = <VAS_API_KEY>
      ```

   `.env` je u `.gitignore`: **ključ nikad ne ide u git**, niti u kod.

2. **Pokrenite sve jednom skriptom**, iz foldera projekta:

   ```sh
   ./start.sh
   ```

   Ako se javi `Permission denied`, prvo pokrenite `chmod +x start.sh`.

3. **Otvorite stranicu.** Skripta na kraju ispisuje adresu u liniji `Page:`, oblika
   `http://localhost:4566/ev-chargers-web-local/index.html?api=http://<id>.execute-api.localhost:4566`.
   Otvorite je u Chrome-u ili Firefox-u.

4. **Gašenje:**

   ```sh
   ./stop.sh
   ```

`start.sh` može da se pokrene i više puta, na primer kad izmenite kod: ponovo radi deploy i šalje novu
verziju stranice.

## Komande

Ovo su komande koje `start.sh` poziva. Korisne su kad nešto menjate i ne treba vam sve iz početka.

| Komanda | Šta radi |
|---|---|
| `docker compose up -d` / `docker compose down` | Pokreće / zaustavlja MiniStack i StackDeck |
| `./bin/npm install` | Instalira npm pakete (Serverless Framework i plugin) |
| `./bin/npm run deploy` | Deployuje sve iz `serverless.yml` |
| `./bin/npm run invoke -- <funkcija>` | Ručno pokreće Lambdu, npr. `./bin/npm run invoke -- syncChargers` |
| `./bin/npm run logs -- <funkcija>` | Šta je Lambda ispisala (`print`) u poslednjih 10 minuta |
| `./bin/npm run url` | Adrese API-ja, u obliku koji radi sa MiniStack-om |
| `./bin/npm run upload -- <adresa API-ja>` | Postavlja `web/` u S3 bucket (`scripts/upload-web.js`) i ispisuje adresu stranice |
| `./bin/npm run info` | Šta je deployovano |

### `node`, `npm`, `npx` i `sls` bez instaliranja Node-a

Skripte u `bin/` pokreću komandu u `node` kontejneru. Možete ih aktivirati jednom po terminalu, **iz foldera
projekta**, pa onda kucati samo `npm ...`:

| Shell | Aktiviranje | Poništavanje |
|---|---|---|
| macOS / Linux (bash, zsh) | `source bin/activate` | `deactivate_node` |
| Windows PowerShell | `.\bin\activate.ps1` | zatvorite prozor |
| Windows cmd.exe | `bin\activate.cmd` | zatvorite prozor |

## Važno o MiniStack-u

- **Sve je u memoriji.** Posle `docker compose down` (ili `./stop.sh`) nema više tabele, Lambdi ni bucket-a.
  Sledeći `./start.sh` sve pravi iznova, uključujući i prvo preuzimanje podataka.
- **API dobija novi ID** posle svakog restarta MiniStack-a (`http://<id>.execute-api.localhost:4566`). Novu
  adresu vidite sa `./bin/npm run url`, a `start.sh` je sam prosleđuje stranici.
- Na macOS-u Docker „spava“ zajedno sa računarom, pa i zakazane Lambde tada ne rade.

## Napomene o podacima

Podatke na OCM unose korisnici, pa nisu uvek uredni.

- Naziv grada se pre upisa i pre pretrage svodi na jedan oblik, ali se **ne spajaju** opštine sa gradovima:
  punjač koji OCM vodi kao „Zemun“ ostaje u Zemunu, pa ga pretraga „Beograd“ ne prikazuje.
- Ako OCM nema naziv grada, grad se određuje iz koordinata, a tek onda iz poštanskog broja.
- Punjač bez koordinata ne može da se prikaže na mapi.
- Punjač obrisan sa OCM-a ostaje u tabeli do sledećeg „čistog“ pokretanja.

## Izvor podataka

Podaci o punjačima dolaze sa servisa [Open Charge Map](https://openchargemap.org). Podloga mape je
[OpenStreetMap](https://www.openstreetmap.org/copyright).