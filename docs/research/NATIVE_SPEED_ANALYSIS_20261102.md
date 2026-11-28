> Historical research snapshot, 2026-11-02. This original report predates the later P89 proof/final decision. Read ../SPEEDS.md, ../HISTORY.md and ../VALIDATION.md for the current status. The text below is preserved as research, not a new execution claim.

# OPPO UDP-203: vorhandene native FF-/REW-Geschwindigkeiten

Stand: 02.11.2026. Unabhängige Offline-Auswertung des Originalplayers aus
`CODEX_OPPO_NATIVE_SPEEDS_ANALYSE_20261102.zip` und der mitgelieferten P86/P88-Belege.
Kein Playerkontakt, keine Hardwaretests, keine Firmware-/RAM-/Patchänderung.

## 1. Ergebnis zuerst

| Bereich | Belastbares Ergebnis | Evidenz / Einschränkung |
|---|---|---|
| BDMV/BDAV Fast → HBI → Video | 13 Fast-Einträge je Richtung. FF maximal **192×**, REW maximal **128×** in dieser geschlossenen Tabellenfamilie | Vollständig statisch zugeordnet; kein Gerätebeleg für Code16/HBI18 |
| Weitere Fast-Raten in dieser Familie | **Keine zusätzlichen** gegenüber den bekannten 13 nachgewiesen | Alle 339 Zeilen aller drei 113-Zeilen-Tabellen untersucht, nicht nur bisheriger Fast-Ausschnitt |
| Zeitlupe | Zusätzlich fünf native Videoraten je Richtung: **0,03; 0,06; 0,13; 0,25; 0,50×** | Originalwerte ±3/6/13/25/50; nicht ohne Weiteres exakte Brüche 1/32, 1/16, 1/8 |
| Normal-/Spezialmodi | Normalindex5, Step vor/zurück, Audio-Step und weitere Reset-/Spezialkommandos vorhanden | Eigenständige Befehle, keine versteckten hohen Fast-Stufen |
| Selektoren 1 / 0 / 8 | **Video / Audio / Demultiplex**, nicht drei Medienarten | Producer und Consumer verbunden; Audio-/Demux-`+8=0` bedeutet nicht 0× oder fehlende Video-Unterstützung |
| Öffentliche SetSpeed-API | Im normalen Backend2 zwölf Skalarfälle: ±2/4/8/16/32/64× | Eigene Einheit 100000=1×; kein allgemeiner Disc-64×-Deckel |
| DVD/VCD/SACD/MPIC | Weitere originale CLI-Code-/Slow-/FastSlow-Verträge vorhanden | Andere Enums. Exakte HBI-/Decoderzuordnung hinter dynamischem Manager nicht vollständig geschlossen |
| Datei/Streaming | Zusätzliche virtuelle und importierte SetSpeed-Wege, außerdem dynamische SupportedRates-Vektoren | Keine zusätzlichen konkreten hohen Videoraten allein daraus bewiesen |
| 64× / 120× | **Am Gerät funktional bestätigt, beide Richtungen einschließlich PLAY und STOP** | P86/P88: Original-Rohcaptures unabhängig dekodiert; keine instrumentierte exakte Geschwindigkeitsmessung |
| 128× FF, >192× FF, >128× REW | In den erschlossenen Video-Tabellen **nicht vorhanden** | Universelle Nichtexistenz in ungeklärten dynamischen/externen Pfaden **nicht bewiesen** |

**Kurzfazit:** Der neue Gewinn ist eine geschlossene Inventur der gesamten
HBI-Tabellenfamilie einschließlich Zeitlupe, Normal-/Spezialmodi, Streamtyp-
Selektoren, anderer API-Einheiten und medienbezogener Frontends. Es wurde keine
zusätzliche, vollständig bis zur Videoanforderung belegte Fast-Stufe oberhalb
der bekannten 13 gefunden. Der stärkste noch ungetestete schnelle Originalmodus
bleibt **Code16 → HBI18 → FF192× / REW128×**. Das ist keine Behauptung, dass jede
andere Medien-/Streaming-Implementierung auf dieselbe Menge beschränkt wäre.

### 1.1 Eindeutige belegte Videoraten, sortiert

Die folgenden Beträge sind **native Sollraten**, keine gemessenen Zeitratios:

- FF schnell: **2, 4, 8, 10, 16, 20, 30, 32, 50, 64, 100, 120, 192×**.
- REW schnell: **2, 4, 8, 10, 16, 20, 30, 32, 50, 64, 100, 120, 128×**.
- Langsam, beide Richtungen: **0,03; 0,06; 0,13; 0,25; 0,50×**.
- Normal: HBI5, Videodatensatz ±100 entsprechend Betrag1×; die REW-Sonderform
  des Normalbefehls ist kein eigenständiger zusätzlich bestätigter Trickmodus.
- Pause, Einzelbild und Reset-/Übergangsoperationen separat; insbesondere
  Datensatzwerte ±1 solcher Operationen **nicht als ±0,01×** zählen.

## 2. Identität, Methode und Evidenzgrade

Original: `SOURCE/01_player_file.elf`, 19.400.116 Byte.

```text
SHA256 14ddec6211280017bf611633706778760978a8a433f4bb1f388cc83c14654c18
```

Adressen dieses Berichts sind virtuelle ELF-Adressen. Der Extraktor benutzt
PT_LOAD zur Dateioffsetauflösung. ARM-Video-Service und Thumb-HBI-/PBMG-/UI-Code
werden ausdrücklich im passenden Modus dekodiert. Werkzeug: LLVM22.1.8.
Lokale Funktionen werden nicht nach einem zufällig benachbarten Exportlabel
benannt. Datenpools/Switchtabellen in Disassembly sind keine Codebeweise.

Evidenzgrade:

- **AM GERÄT BESTÄTIGT:** gelieferte P86/P88-Rohzustände plus Operatorbelege.
- **ORIGINALCODE ZUGEORDNET:** Originalguard, Mapper, Datensatz und jeweiliger
  Consumer verbunden; daraus folgt nicht jede Medienkombination am Gerät.
- **KANDIDAT:** echter Frontend-/Objektvertrag, aber Rate/HBI oder dynamischer
  Zielconsumer noch offen.
- **OFFEN:** mit diesen Dateien nicht geschlossen; keine Zahl ergänzt/erraten.

Unabhängige Suche über die bekannte 13er-Liste hinaus:

1. Originale BDMV- und BDAV-Mapper samt Rückübersetzer ausführen: Fast, Slow,
   Normal, ungültige Codes und Modi; Grenzen aus den Originalbranches.
2. Vier HBI-Index→Zeilen-Switches vollständig auslesen, inklusive Index0..5.
3. Selektor-Deskriptor bis Sentinel verfolgen und **alle 339 Datensätze** lesen.
4. Ganzdateisuche nach gleichartig aufgebauten, ausgerichteten 32-Byte-Reihen
   mit IDs0..N: drei Treffer mit jeweils113 Einträgen, keine vierte solche Reihe.
   Das ist bewusst ein strukturgebundener Suchtest, kein Beweis gegen andere
   Tabellenformate, Laufzeitvektoren oder externe Libraries.
5. Streamtyp-Producer, SM-Setter, Video-Service und Übergabe an `rm_set` verfolgen.
6. Andere Medien-CLIs, Audio-/CDDA-Statusmapper, Scalar-API, virtuelle/Import-
   Setter, unterstützte-Raten-Vektoren und Displaygrenzen separat untersuchen.
7. P86/P88 nicht nur nach Summary bewerten: alle40 Rohzustände neu dekodieren,
   Prozess-/Threadidentität und Rücknahme gegen Originalbytes prüfen.

`QA/VERIFICATION.json`: PASS. 11 Eingabe-Manifestdateien, 530 innere Proof-
Manifestdateien, ZIP-CRC, 3.084 Mapper-Testfälle, alle13/52 bisherigen Befunde
reproduziert,19 Rückübersetzungen,76 eindeutige HBI-Routen. Vier negative
Kontrollen erfolgen ausschließlich an Python-Arbeitsspeicherkopien.

## 3. Vollständiger BDMV-/BDAV-Eingaberaum

### 3.1 Mapper und Grenzen

| Funktion / Ort | Originale Entscheidung | Folgerung |
|---|---|---|
| BDMV `0x002BEFD0` | Mode0 Fast, Mode1 Slow; andere Modi in dieser Routine Fehler | Nicht mit anderen CLI-/API-Modes vermischen |
| `0x002BEFD8` | `cmp r2,#16` | Fast-Codes oberhalb16 werden verworfen |
| `0x002BEFDA` | `bhi` zum Fehlerarm | Unsigned; auch `0xffffffff` wird nicht akzeptiert |
| `0x002BF02A..2C` | `subs r2,#1; cmp r2,#4` | Slow-Codes1..5, Code0 ungültig |
| BDAV `0x002B5ED4` | Gleicher Mappinginhalt und gleiche Domäne | Codebeleg für BDAV, kein BDAV-Hardwarebeleg aus P86/P88 |
| Reverse-Mapper `0x002BF05C` | HBI0..18 → Mode/Code | Exakte inverse Zuordnung der19 gültigen Eingabefälle |

Fast akzeptiert Code0 und die13 Fast-Codes. Codes1,2,4 fehlen im Fast-Modus.
Code0 → HBI5 ist Normal. Ungültige Eingaben liefern **`0xA6000001`**, nicht ein
zusätzliches Rate-Preset. Mode1/Code1..5 verwendet einen anderen Eingaberaum.

Der neue Prüfer testet die Originalinstruktionen für beide Vorwärtsmapper mit
Modi0/1/2/3/255/`0xffffffff` und allen Bytecodes plus `0xffffffff`. Seine
Schleifengrenzen sind Testabdeckung; die Fähigkeiten folgen aus CMP/BHI/TBB,
nicht aus einer künstlichen `range(17)`-Annahme.

### 3.2 Fast-Code → HBI → Originalzeilen

Alle Zeilen sind IDs in der Selektor1-Tabelle. A steht für signierten
Streamzähler `>0`, B für `<=0`. Zunächst **nicht** als unterschiedliche Medien
oder automatische Vorwärts-/Rückwärtsentscheidungen interpretieren.

| Code | HBI | FF roh / × | REW roh / × | FF Zeile A/B | REW Zeile A/B | Hardwarestand |
|---:|---:|---|---|---|---|---|
| 3 | 6 | +200 / 2 | −200 / 2 | 16 / 52 | 29 / 65 | Statisch |
| 5 | 7 | +400 / 4 | −400 / 4 | 17 / 53 | 30 / 66 | Statisch |
| 6 | 8 | +800 / 8 | −800 / 8 | 18 / 54 | 31 / 67 | P86/P88-Stufen vorhanden |
| 7 | 9 | +1600 / 16 | −1600 / 16 | 19 / 55 | 32 / 68 | P86/P88-Stufen vorhanden |
| 8 | 10 | +3200 / 32 | −3200 / 32 | 20 / 56 | 33 / 69 | P86/P88-Stufen vorhanden |
| 9 | 11 | +2000 / 20 | −2000 / 20 | 21 / 57 | 34 / 70 | Statisch |
| 10 | 12 | +5000 / 50 | −5000 / 50 | 22 / 58 | 35 / 71 | Statisch |
| 11 | 13 | +6400 / 64 | −6400 / 64 | 23 / 59 | 36 / 72 | **P86 FF/REW + PLAY/STOP** |
| 12 | 14 | +10000 / 100 | −10000 / 100 | 24 / 60 | 37 / 73 | Statisch/CLI; kein Gerätelog |
| 13 | 15 | +1000 / 10 | −1000 / 10 | 25 / 61 | 38 / 74 | Statisch |
| 14 | 16 | +3000 / 30 | −3000 / 30 | 26 / 62 | 39 / 75 | Statisch |
| 15 | 17 | +12000 / 120 | −12000 / 120 | 27 / 63 | 40 / 76 | **P88 FF/REW + PLAY/STOP** |
| 16 | 18 | +19200 / 192 | −12800 / 128 | 28 / 64 | 41 / 77 | **Nur statisch; P89 nicht gelaufen** |

Die nichtmonotone Codefolge ist real: Code9 ist20×, Code13 ist10×.
Keine Interpolation aus Codewert oder physischer Stufennummer zulässig.
Die beiden Zählerzweige haben gleiche Fast-Raten, aber unterschiedliche
Datensatzzeilen und teilweise andere Steuerfelder. **Nicht** blind austauschen.

### 3.3 Zeitlupe und Normal

| Slow-Code / Mode1 | HBI | FF-/REW-Rohbetrag | Nominal × | FF Zeile A/B | REW Zeile A/B |
|---:|---:|---:|---:|---|---|
| 1 | 4 | 50 | 0,50 | 42 / 78 | 47 / 83 |
| 2 | 3 | 25 | 0,25 | 43 / 79 | 48 / 84 |
| 3 | 2 | 13 | 0,13 | 44 / 80 | 49 / 85 |
| 4 | 1 | 6 | 0,06 | 45 / 81 | 50 / 86 |
| 5 | 0 | 3 | 0,03 | 46 / 82 | 51 / 87 |

Vorzeichen FF positiv / REW negativ. Exakte1/8-,1/16-,1/32-Wiedergabe ist aus
den gerundeten Prozentwerten allein nicht bewiesen. Diese Werte nicht mit den
anderen Slow-CLI-Enums verwechseln, die bei Code0 beginnen.

Mode0/Code0 → HBI5 → FF Zeile4 (+100); REW Zeile5 bei positivem Zähler bzw.
Zeile6 bei nichtpositivem Zähler (−100). HBI6 ist **2×**, nicht1×.

## 4. HBI-Mapper, Default und Tabellenstruktur

### 4.1 Alle vier HBI-Zweige

`0x001B2578` prüft Richtung/Index/Zähler und wählt Original-TBB/TBH-Fälle:

| Bedingung | Tabelle | HBI0..4 | HBI5 | HBI6..18 |
|---|---|---|---:|---|
| Zähler>0, FF | TBH `0x001B2590` | 46,45,44,43,42 | 4 | 16..28 |
| Zähler>0, REW | TBB `0x001B260C` | 51,50,49,48,47 | 5 | 29..41 |
| Zähler<=0, FF | TBB `0x001B2676` | 82,81,80,79,78 | 4 | 52..64 |
| Zähler<=0, REW | TBB `0x001B26E0` | 87,86,85,84,83 | 6 | 65..77 |

Index6 besitzt in den originalen Switches teils ausgelagerte MOV/BX-Stubs;
eine lineare tabellarische Annahme reicht nicht. Der Extraktor folgt dem
tatsächlichen Tabellenziel und prüft `movs r0,#row; bx lr`.

Indizes außerhalb0..18 bzw. ungültige Richtungen gelangen zum Default:
`0x001B2748` liefert **Kommando112 (`0x70`)**. Das ist kein verborgenes Highspeed-
Preset. Der Apply-Einstieg `0x001AE67C` vergleicht gegen112 und verzweigt bei
Gleichheit über `0x001AE686` nach `0x001AEDD0`:

```text
0x001AEDD0  mvn r0,#0x16       -> 0xffffffe9 = -23
0x001AEDD4  b   0x001AEDD8
0x001AEDD8  gemeinsamer Epilog
```

**Korrektur einer möglichen Fehlinterpretation:** Der Default gibt nicht
automatisch Erfolg0 zurück. Der nahe `movs r0,#0` bei `0x001AEDD6` ist ein
anderer Eintritt in denselben Epilog. Es gibt außerdem keinen hier belegten
generischen Schutz gegen beliebige übergroße direkte Apply-Kommandos; deshalb
keine Empfehlung, zufällige IDs zu probieren.

**Zweite, wichtige Grenze:** Der normale HBI-Setter prüft die Mapperausgabe
bereits bei `0x001B303E` gegen112 und fängt sie bei `0x001B3042` ab.
`0x001B30E2` liefert dann **7**, ohne Apply aufzurufen. Also ausdrücklich:
ungültiger Index → Kommando112 → nativer Setter7; nur ein **direkter**
Apply(112)-Aufruf würde −23 liefern. Diese beiden Fehleroberflächen sind nicht
gleichzusetzen.

### 4.2 Deskriptor und alle Tabellen

`0x00C7A8D8` enthält Paare aus Streamtyp und Tabellenbasis:

| Selektor | Basis VA | Dateioffset | Einträge | Bedeutung |
|---:|---|---|---:|---|
| 1 | `0x011DE9FC` | `0x011D69FC` | 113 ×32 B | Video |
| 0 | `0x011DF81C` | `0x011D781C` | 113 ×32 B | Audio |
| 8 | `0x011E0678` | `0x011D8678` | 113 ×32 B | Demultiplex |
| `0xffffffff` | 0 | — | Ende | Sentinel |

Datensatzformat, jeweils acht little-endian32-Bit-Wörter:

| Offset | Belegte Rolle | Nicht behauptet |
|---:|---|---|
| +0 | Kommando-/Zeilen-ID0..112 | Kein HBI-Index |
| +4 | `x_sm_set`-/SM-Operation-Key | Nicht überall Video |
| +8 | Bei Video-PBMODE-Key `0x04000010`: signed Sollrate | Audio-/Demux-Feld nicht als Prozent interpretieren |
| +0x0C | Weiterer Moduswert, wird in PBMODE-Struktur kopiert | Enum-Namen nicht universell rekonstruiert |
| +0x10 | Weitere Steueroperation/-daten | Keine pauschale Rate |
| +0x14 | Weiterer Callback-/Event-/Operations-Key | Genaue Bedeutung je Datensatz prüfen |
| +0x18 | Zusätzlich ausgewertetes Auswahl-/Befehlsflag | Enum vollständig offen |
| +0x1C | Zusätzliches Steuerflag | Enum vollständig offen |

Alle Rohwörter, Originalbytes, Flags und Adressen stehen in
`EVIDENCE/ALL_STREAM_RECORDS.csv`; dort ist keine unbekannte Semantik ergänzt.
Die drei Originaltabellen unterscheiden sich wesentlich in Operationskeys und
Steuerfeldern. Audio und Demux haben in diesem Layout durchgängig `+8=0`.
Das bedeutet **nicht**, dass Video0× abspielen soll oder Audio/DVD nicht spulen
kann; diese Streamtypen erhalten andere Operationsverträge.

### 4.3 Warum die Selektorbedeutung bewiesen ist

Nicht nur Tabellenähnlichkeit:

```text
Namen-Pointertabelle 0x00C7F2D8:
 PrimaryVideo / SecondaryVideo / PrimaryAudio / SecondaryAudio /
 Demultiplex / ReVideo
   ↓ native Stream-Open-Verzweigung 0x001B570E..0x001B5732
 Videoarten 0/1/5 -> SP+0x70 = 1 bei 0x001B579A
 Audioarten 2/3   -> SP+0x70 = 0 bei 0x001B5B76
 Demultiplex 4    -> SP+0x70 = 8 bei 0x001B5C84
   ↓ x_sm_open_stream bei 0x001B5D30
   ↓ Typ wird bei 0x001B5DD8 in group+0x130 kopiert
 stream beginnt bei group+0x128, also stream+8 = Typ
   ↓ 0x001AE7A8 liest stream+8
   ↓ Auswahl über Deskriptor 0x00C7A8D8
```

Damit ist „Selektor0 = anderes Medium mit eigenen schnelleren Raten“ für diese
Deskriptoren widerlegt. Queries für diese Typen verwenden außerdem getrennte
Keys: Audio `0x0450000B`, Video `0x0400001B`, Demux `0x05000001`.

## 5. Vom Originalcode zur Video-/Decoderanforderung

### 5.1 Geschlossener Teilpfad

```text
BDMV-Mapper 0x002BEFD0   /   BDAV-Mapper 0x002B5ED4
  -> HBI-Index
  -> HBI-SetSpeed-Korridor / Mapper 0x001B2578
  -> konkrete Kommando-ID je Richtung und Zählerzweig
  -> Stream-Apply 0x001AE67C
  -> Streamtyp-Auswahl und Originaldatensatz
  -> Video-Key 0x04000010, signed Rate
  -> x_sm_set bei 0x001AE9C6, Struktur64 B
  -> registrierter video_strm_hdlr
  -> Set-Callback 0x0072CA58 [ARM]
  -> Klasse0x04000000, Dispatch 0x00729480
  -> PBMODE-Handler 0x0072AE60
  -> rm_set 0x00782DEC, setting 0x110, Struktur64 B
```

BDMV-Aufrufer des Mappers u.a. `0x002C639A`, `0x002C660E`; BDAV u.a.
`0x002B5F92`, `0x002B6766`, `0x002B689A`. Der BDMV-/BDAV-Codebeleg umfasst
die Mapper und den gemeinsamen Übergabepfad, **nicht** eine Geräteprüfung aller
Titel, Discarten, Container oder Seek-/Decoderkonstellationen.

Zwischenstück zum nativen Interface: Nach erfolgreichem Mapper lädt
`0x002C63D6` den HBI-Index aus SP+0x0C; `0x002C63DC` ruft `0x0020446C`.
Dieser Interfacewrapper beschafft das Playerobjekt, ruft verschachtelte
Vtable-Accessor-Methoden und bei `0x002044C0` die Methode an Vtable+0x28 auf.
Auf HBI-Seite existiert der Wrapper `0x001D3C8C`, der seine Argumente bei
`0x001D3CB4/B6` nach r0/r1 kopiert und bei `0x001D3CB8` den tatsächlichen
SetSpeed-Body `0x001B2F44` aufruft. Dieser benutzt Richtung und HBI-Index,
nicht den ursprünglichen PBMG-Fastcode.

Die C++-Objektkette enthält indirekte Calls: ein bestimmtes Laufzeitobjekt
darf nicht allein anhand des BLX als eindeutig rekonstruiert gelten.
P86/P88 verbinden für die getesteten BDMV-Modi die Frontendauswahl mit dem
tatsächlich beobachteten HBI-Zustand. Die numerische Mapper-/Tabellenkette
ist statisch geschlossen; nicht jede beliebige virtuelle Medieninstanz ist
damit identifiziert.

### 5.2 Skalierungsbeleg und ABI

| Ort | Datenfluss |
|---|---|
| Video-Apply `0x001AE862` ff. | Gewählter Datensatz wird im Streamzustand ab +0x84 geführt |
| `0x001AE962` | Lädt signiertes32-Bit-Ratewort aus Stream+0x88 (= Datensatz+8) |
| `0x001AE96E / 0x001AE970` | Derselbe Wert an SP+0x20/+0x24 |
| `0x001AE9C2` | Argument zeigt auf SP+0x18; ausgehend also Struktur+8/+0x0C |
| `0x001AE9C6` | `x_sm_set(handle,key,payload,64)` |
| `0x0072AF2C / 0x0072AF30` ARM | Eingangsstruktur+8/+0x0C → r11/r10 |
| `0x0072AFAC / 0x0072AFB0` ARM | r11/r10 → SP+0x1BC/+0x1C0 |
| `0x0072B08C` ARM | Ausgangsstruktur beginnt SP+0x1B8: Ratewörter dort +4/+8 |
| `0x0072B0A8 / AC / B4` ARM | setting0x110, Handle context+0xF8, `rm_set` |

Die Zahlen werden auf diesem Teilpfad **nicht auf8/16/32 begrenzt, geteilt oder
auf eine kleinere Enum reduziert**. Im Video-Open-Handler setzt
`0x00729008` den Wert100; `0x00729014/1C` speichern ihn in context+0x368/+0x36C.
Genau diese Felder werden bei `0x0072AE80..9C` mit PBMODE+8/+0x0C aktualisiert.
Das verknüpft Normal100 mit den Fast-/Slow-Prozentwerten, statt die Einheit nur
aus den Zahlen zu erraten.

Service-Identität: Registrierung `0x0072D9FC..0x0072DA90`, Name
`video_strm_hdlr` bei `0x00F8FA1A`, Parent `generic_sess` bei `0x00C81C6F`;
Set-Callback wird als `0x0072CA58` registriert. Die Tabelle bei `0x00729504`
enthält das Ziel `0x0072AE60` und ist **Daten**, nicht ARM-Instruktionen.

**Grenze:** Übergabe an RM beweist eine native Videoanforderung, nicht dass jede
Rate für jeden Codec von der nachfolgenden Hardware korrekt ausgeführt wird.
Die im anderen Konfigurations-/Openpfad sichtbaren Componentklassen0x40/0x110
sind nicht allein die setting-ID0x110. Auch ein dort geöffneter Handle darf ohne
vollständige Objektverkettung nicht pauschal mit jedem context+0xF8 gleichgesetzt
werden. Ein globales „Decoder unterstützt beliebige Rate“ folgt hieraus nicht.

## 6. Was über Fast hinaus in den Tabellen steckt

### 6.1 Einzelbild und Spezialbefehle

`HBI_Dec_Step` bei `0x001B3E04` prüft einen Zustandsvertrag
`(state & ~2) == 5` und Richtung. Video vorwärts nutzt Kommando13
(`0x001B3E50/58`, Apply `0x001B3E5A`), rückwärts14
(`0x001B3E6E/76`, Apply `0x001B3E78`), Audio-Step15 bei `0x001B3EB0` ff.
Strings `STEPF_V`, `STEPR_V`, `STEP_A` stützen die Benennung.

Weitere direkt ausgewählte Kommandos:

| ID | Originalhinweis | Caller/Apply-Korridor | Bewertung |
|---:|---|---|---|
| 99 | `RST3` | `0x001B3670` ff. | Übergang/Spezialbefehl, keine weitere Fast-Rate |
| 100 | `RSTR3` | `0x001B3690` ff. | Rückwärtsgegenstück, Abkürzung nicht ausgeschrieben |
| 106 | `SP1` | `0x001B337A` ff. | Spezialphase, keine1%-Rate behauptet |
| 107 | `SPR1` | `0x001B338E` ff. | Rückwärtsgegenstück |

Videozeilen13,14,99,100,106,107 enthalten ±1 bei Key `0x04000010`, jedoch in
einem anderen Befehls-/Moduskontext. Sie als0,01× zu verkaufen wäre derselbe
Fehler wie zufällige Integerwerte als zusätzliche192×-Tabellen zu zählen.
Weitere ungenutzte Fast-Magnituden wurden in diesen113 Videozeilen nicht gefunden.

### 6.2 Zwei weitere kleine Tabellen sind keine Ratentabellen

Deskriptor `0x00C7A8F8` enthält1→`0x011E063C`,2→`0x011E14D4`,
3→`0x011E1498`. Jeweils drei20-Byte-Datensätze mit IDs0,1,112,
Steueroperationen2/7/0 und Keys `0x00100000`/`0x00200000`. Ihr Format und
Consumerkontext liefern keine weitere numerische Spulgeschwindigkeit.

### 6.3 STC-Preflight vollständig erfasst

`0x001B2850` bildet `command−6`, prüft unsigned `<=81`, liest ein Byte ab
`0x00C7DB52` und einen signed16-Wert ab `0x00C7DBA4`. Übergabe über
`x_sm_set(0x04E00003,...,8)`, Diagnose
`SM_BDP_SET_TYPE_STCUPDATE_FREQUENCY` bei `0x00C7DCDE`.

Alle82 Einträge stehen in `STC_PREFLIGHT.csv`:

- Kommando6: −100/Flag1.
- Kommandos7..51: 0/Flag0.
- 52..64: die13 FF-Raten,65..77 die13 REW-Raten.
- 78..87: die fünf Slow-Raten je Richtung.
- Außerhalb dieses Tabellenfensters: Default0/0 im Helper.

Das ist eine STC-Begleit-/Synchronisationsanforderung, **keine zusätzliche
Decoder-Geschwindigkeitsmenge**. Ein weiterer Key `0x04E00004` bei
`0x001B28A4` betrifft den STC-STEP-Vertrag.

## 7. Andere native Medien-/API-Pfade

### 7.1 Scalar-API `IMtkPb_Ctrl_SetSpeed`

Eigenständiger Einstieg `0x00111594` → `0x001130A6`.
Die aktive Slotstruktur bei `0x01A1D0D0` hat32-Byte-Stride und Slots0..5;
Backend2 ruft `0x00179F68`, Backend1 `0x0019A9DC`. Ein weiterer Zweig kann0
zurückgeben, ohne einen Setter aufzurufen: Rückgabe0 allein ist kein Modebeweis.

Im normalen Backend2 führt `0x00179FC4` zu `0x00176EE4`. Der Parser enthält
zwölf echte signed-Vergleichsblätter:

| Absoluter API-Wert | Nominal × | erzeugter PBMG-Code |
|---:|---:|---:|
| 200000 | 2 | 3 |
| 400000 | 4 | 5 |
| 800000 | 8 | 6 |
| 1600000 | 16 | 7 |
| 3200000 | 32 | 8 |
| 6400000 | 64 | 11 |

Jeweils positiv/negativ, eigene Skalierung **100000=1×**. Die lokalen
Richtungsselektoren0/2 sind **nicht** BDMV-Mode0/1 für Fast/Slow.
Der gesondert abgefangene Wert100000 sowie0 und unbekannte Werte liefern in
diesem Parser keinen zusätzlichen Fast-Modus; Fehler −1.
Ab `0x0017711A` folgt `0x002416DC` → `0x00240238` → UOP12/13 über
`0x001524B8` bei `0x0024039A`.

Wichtig: Das ist kein Gegenbeweis zu BDMV120/192. Backend2 besitzt außerdem
einen Alternativzweig bei Globalbyte `0x011DE6AB==1` nach `0x001903DC`
(Normalweg u.a. `0x0018FD24`). Dessen vollständiger Vertrag wurde nicht
geschlossen. Ein API-lokales64×-Maximum nicht auf alle Playerpfade übertragen.

### 7.2 Audiofile- und CDDA-Statusübersetzer

`0x00241628` / diagnostisch
`pbmg_file_audio_file_trick_play_speed_map` ist **Status**, kein allgemeiner
SetSpeed-Validator. Er fragt über `0x0023A3E0` aktuellen Enginezustand ab;
Faststates3/4 wählen die Übersetzung. Der Vergleich bei `0x0024168E` und die
Tabelle `0x00241696` behandeln Code<=12; gültig sind3,5,6..12, andere
führen auf0. Caller u.a. `0x0014AD96`.

CDDA nutzt eine eigene Abbildung ab `0x0014FD40`, Aufruf
`0x0023A3E0` bei `0x0014FD58`. Faststates3/4, Slowstates5/6.
Fastvergleich `0x0014FDC2`, Tabelle `0x0014FDCA`: ebenfalls bis12;
Slowtabelle `0x0014FE02`: Codes1..5, bei ungültigem Slowcode Fallback1.
Caller `0x0014FE4A/9A/EA`. Strings bei `0x00C41902/81` stützen CDDA-Rolle.

Beide liefern einen **Statusausgabe-Vertrag**, nicht den Nachweis, dass der
physische BDMV-Setter Code13..16 verbietet. Aus Audio-/CDDA-Fallback0 folgt
auch keine globale Abwesenheit entsprechender Enginezustände.

### 7.3 Registrierte medienbezogene CLI-Verträge

Die Zuordnung basiert auf der jeweiligen Registrierungstabelle, ihrem
**Start-Target samt Start-Hilfe** und dem Forward-/Reverse-Funktionspointer,
nicht auf dem nächstliegenden Exportnamen.

| Namespace | Registrierung / Startcode | Forwardcode | Reversecode | Statisch akzeptierte Ordinalräume |
|---|---|---|---|---|
| MPIC | `0x01204248`, Start `0x002E3CE8` | `0x002E3B28` | `0x002E3A54` | FF und REW: Fast0..7, Slow0..3, FastSlow0..9 |
| VCD | `0x01204860`, Start `0x002E78E0` | `0x002E721C` | `0x002E7B10` | FF Fast0..7/Slow0..3/FastSlow0..9; REW dieses Handlers Fast0..7 |
| SACD | `0x01204DF0`, Start `0x002E8F94` | `0x002E89A0` | `0x002E8F28` | FF Fast0..7/Slow0..3/FastSlow0..9; REW dieses Handlers Fast0..7 |
| DVD-Video | `0x012050C8`, Start `0x002EA824` | `0x002E9F3C` | `0x002E9EB0` | FF Fast0..12/Slow0..3/FastSlow0..9; REW Fast0..12/Slow0..3 |

Präzise Beispiele der Originalguards:

- VCD: Fast-CMP **`0x002E7292`**, Slow `0x002E7240`, FastSlow `0x002E72A4`.
  `0x002E72BA` gehört bereits zum Hilfe-/Fehlerausdruck, nicht zum Fast-CMP.
- SACD: `0x002E8A16`, `0x002E89C4`, `0x002E8A28`.
- DVD: Fast `0x002E9FB2`, Slow `0x002E9F60`, FastSlow `0x002E9FC4`;
  Reverse-Fast-CMP `0x002E9EF8`, geteilter Grenzbranch bei `0x002E9ECC`.
- MPIC: Fast/Slow/FastSlow FF `0x002E3B8E/46/A0`,
  REW `0x002E3ABA/72/CC`.

Die CLI-Hilfe bewirbt etwa Fast0→1×,1→2×,2→4×,…,7→100× bzw.
bei DVD…12→120×; Slow0→1/2,1→1/4,2→1/8,3→1/16. FastSlow-Hilfe
bietet einen Bereich um Normaltempo (0→0,6 bis9→1,5) an.
**Diese Hilfetexte sind keine bis HBI/Video geschlossenen Ratebeweise.**
Insbesondere fehlende Zwischenwerte hinter `...` nicht interpolieren und
DVD-Code12→120× nicht mit BDMV-Code12→100× verwechseln.

Forward/Reverse erzeugen tatsächlich UOP12/13 mit einem12-Byte-Argumentvertrag.
DVD/MPIC über `0x002DB830`, VCD/SACD direkt `0x002168F0`;
`0x002DB830` konvertiert den Code nicht, sondern reicht ihn u.a. bei
`0x002DB844` an `0x002168F0` weiter. Dort Engine1..5, Entry-Auswahl aus
`0x01297F58+(index−1)*0x14`, dann `CPBEntry::Submit` bei `0x00215B74`,
Factory `0x00218960` und Queuepfad `0x0021AF22`.

**Offene Kante:** welcher konkrete vom jeweiligen Start erzeugte Manager und
Command-/Vtable-Zweig den Ordinalcode in eine Rate/HBI übersetzt. Die generischen
`mrForward`/`mrReverse`-Basismethoden `0x00218440/48` liefern
`0xA6050001` als nicht implementierte Basis, nicht die DVD-Tabelle.
Diese offene dynamische Zuordnung sitzt nicht zwingend außerhalb des ELF.
Sie mit dem Streaming-Import gleichzusetzen wäre unbelegt.

Die Inventur enthält daher148 CLI-Fallzeilen aus19 belegten Verträgen mit
HBI und Rate ausdrücklich `null`. Sie behauptet nicht148 zusätzliche
Geschwindigkeiten. Zusätzliche argc-, A/N-Option- und Verfügbarkeitsprüfungen
bleiben relevant: bei Forward prüft Mode2 u.a. den erweiterten Argumentcount.

### 7.4 Datei-/USB-/Netzwerk-/Streaming-Grenzen

Backend1 der Scalar-API: `0x0019A9DC` / `0x0019AA54` → `0x0024FC34`.
Nach Nullprüfung wird über Vtable+0x90 am Objekt indirekt aufgerufen;
der Skalar wird ohne hier belegte normale Backend2-Begrenzung weitergereicht.
Der konkrete virtuelle Consumer ist **offen**, nicht automatisch eine DSO.

Separat existiert der echte Import **`IMtkStream_SetSpeed`**:
ARM-PLT `0x0002FFFC`, GOT `0x011D84A0`, ein gefundener Thumb-BLX bei
`0x0094541E` im UI-Speedhandler. Dessen Literale enthalten u.a. positive und
negative200000/400000/800000/1600000/3200000. Die Implementierung dieses
Imports fehlt im gelieferten Paket. Diese positiven Zahlen und die äußere
API-Ähnlichkeit beweisen weder dessen absolute Maximalrate noch eine Verbindung
zu genau dem genannten Backend1-Vtable-Call.

Ein weiterer nativer SupportedRates-Pfad bei `0x0037A4E0..0x0037A61C`
scannt12-Byte-Datensätze: für Richtung0 object+0xB8/+0xBC (begin/end),
für Richtung1 +0xC4/+0xC8. Erstes Wort wird mit angefragter Rate verglichen;
nicht gefunden →5, ungültige Richtung →2. Der Getter um `0x00370AE0`
delegiert über Globalroot `0x0129B164`, Vtable+0x14.
Ohne konkreten Objektproducer/gefüllte Vektoren lässt sich keine zusätzliche
Rate aus bloßer Existenz dieses Containers ableiten.

Datei, USB und Netzwerk sind zudem **Quell-/Transportarten**, nicht die hier
bewiesenen Streamtypselektoren. Aus einem Filename-/UI-Zweig kann man nicht
ableiten, dass jeder BDMV-, DVD- und File-Decoder denselben Manager verwendet.
Für eine universelle Medienmatrix fehlen die dynamischen Zuordnungen und die
externe Streaming-Implementierung; die Lieferung kennzeichnet dies statt
einen falschen Gesamtdeckel zu behaupten.

## 8. Einschränkungen richtig lokalisieren

### 8.1 HBI15..17: Diagnosezweig, kein bewiesener Rateblocker

```text
0x001B3096  sub.w r3,r4,#15
0x001B309A  cmp   r3,#2
0x001B309C  bhi   0x001B30C2       ; außerhalb15..17
0x001B309E  lädt Globalbyte 0x01297E2C
0x001B30A2  cbnz  ...0x001B30E6    ; früher Return
```

Bei Globalbyte0 und HBI15..17 führt der Code über `0x001B1980` /
`0x001B198C` Diagnosebyte/-halbwort bei `0x011E1588/8A` auf0 und kehrt0
zurück. Außerhalb des Bereichs setzt der andere Arm die Diagnosewerte1/255.
Strings bei `0x00C7E298/C0` sagen ausdrücklich „reduce log“ / „resume log“.

P88 ergänzt rohe Messwerte: HBI17, Globalbyte0, Diagnose `00000000` während
120×; Normalcapture etwa `0100ff00`. Damit ist die pauschale Aussage
„Globalbyte0 sperrt120×“ **widerlegt**. HBI18 liegt außerhalb dieser Bedingung;
daraus folgt aber kein Gerätebeweis für192×/128×.

### 8.2 Text-/GUI-Grenze >8

Der Original-Frontend-Switch ist enger als der Decoderpfad:

| Ort | Originalverhalten | Risiko |
|---|---|---|
| `0x008FC248/4A` | `cmp r3,#8; bhi 0x008FC2A8` | Hoher Fastcode nimmt Fallback |
| `0x008FC2A8` | `movs r4,#0` | Null als späterer Textsource-Pointer |
| `0x008FC2D6/DA` | `mov r1,r4`, Aufruf `strcpy` | Null-Source auf diesem erreichten Pfad möglich |
| `0x008FC302/04` → `0x008FC3B0` | REW-Analogon | Gleichartige Gefahr, Copy bei `0x008FC3C6` |
| `0x0094CF0C/0E` → `0x0094CF9A` | FF-GUI >8 → r3=0 | Ungültige Darstellung/GUI-Übergabe |
| `0x0094D008/0A` → `0x0094D05C` | REW-GUI-Analogon | Entsprechender GUI-Fallback |

Statisch ist das ein konkreter **Darstellungs-/Pointerfehlerkandidat**, keine
Engine-Geschwindigkeitsgrenze. Der historische Signalhandler-/`pause()`-Befund
steht im Brief; die gelieferten neuen erfolgreichen Proofs enthalten keinen
neuen fehlgeschlagenen Stack, der jeden früheren Absturz kausal beweisen würde.
P86/P88 verwenden den funktionsfähigen Anzeigepfad und beweisen danach64/120.

**Voraussetzung jedes künftigen Highcode-Tests:** vorhandenen sicheren
Display-/GUI-Weg beibehalten; die Codes nicht ungeschützt in unveränderte
Original-Textswitches >8 schicken. Dieser Audit erzeugt keinen Anzeigepatch.

### 8.3 Weitere Grenzen

- BDMV-/BDAV-Eingabeguards: konkrete Code-/Modedomäne, Abschnitt3.
- HBI-Guards: Richtung und Index0..18, Default−23 beim nachgelagerten Apply.
- Apply: nur ausgewählte/aktive Streams werden bedient; eine Tabellenzeile
  allein garantiert weder Streamexistenz noch erfolgreichen RM-/Decoderreturn.
- Scalar-Backend2: API-eigene ±64-Grenze, nicht BDMV.
- Audiofile/CDDA: Statusausgabegrenzen, nicht universeller physischer Setter.
- CLI: eigener Enumraum, Argument-/Objektverfügbarkeit, anderer Medienmanager.
- Decoder/Hardware: tatsächliche zeitliche Rate und Medien-/Codecgrenzen bleiben
  getrennt von der originalen Sollanforderung.

Zusätzliche reale HBI-SetSpeed-Gates, nicht aus dem Diagnosebyte erraten:

| Ort | Bedingung / Wirkung |
|---|---|
| `0x001B2F44` | Entry mit r0=Richtung, r1=HBI-Index; sichert diese in r6/r4 |
| `0x001B2F5E..70` | Helper `0x001B4DE4` muss0 liefern; Fehlerdiagnose/Returnarm |
| `0x001B2F78..94` | Gleiche Richtung/Index wie Shadow `0x0128AA58` kann nur STC-Preflight auslösen, ohne neue Videoanforderung |
| `0x001B2F96..AE` | Bei Richtungswechsel weitere Stream-/Zustandshelper; kein bloßer Tabellenzugriff |
| `0x001B2FB0..302C` | Optionaler SM-Zustandsumschaltpfad mit eigenen Rückgabefehlern |
| `0x001B3032/34` | Shadow-Richtung/Index werden gespeichert, noch kein alleiniger Decodererfolg |
| `0x001B303A..4C` | Mapper; Default112 →7; STC-Preflight muss0 liefern |
| `0x001B3052/54/56` | Globalzustand `*(0x01289218+0x1AA0)=*(0x0128ACB8)` muss3 sein, um den hier sichtbaren Apply-Arm zu betreten; sonst zum Diagnose-/Returntail |
| `0x001B305C/62` | `0x001AE628`, danach `0x001AE67C`; Applyfehler führt zum Fehlerarm |
| `0x001B307A..90` | Wartet anschließend auf Event0x200 mit Timeoutargument10000 über `x_ev_group_wait_event_timeout` |
| `0x001B30DE/E2/E6` | Lokale Fehler3 / ungültiges Kommando7 / normal0 |

Die genaue benannte Enum-Semantik des HBI-Globalzustands3 wird hier nicht
erfunden. Er ist insbesondere nicht allein wegen gleicher Zahl automatisch
PBMG-Engine-FF-State3. Diese Guards zeigen, warum ein HBI-Shadow oder Return0
allein keine universelle Ausführungs-/Durchsatzgarantie ist. Sie liefern aber
keinen Hinweis auf zusätzliche numerische Fast-Stufen.

## 9. P86/P88: unabhängige Hardware-Evidenzkorrelation

| Proof | Archiv-SHA256 | Inhalt / geprüfte Identität |
|---|---|---|
| P86 | `55e59b8175552f498597930d1ae5de5ada7c8ab99bf1f338ddddb7be4381b057` | 257 Manifestdateien; PID8896/start943; playback13313/start1429 |
| P88 | `ef05cb03078c9d34ce2fe977ab05373cbb47d4d976cdcedcb3dc76e44f82e4b1` | 273 Manifestdateien; PID9014/start1023; playback13404/start1508 |

Jedes Archiv enthält20 Phasen. Der neue Prüfer benutzt die rohen
`*_state_stdout.bin` und `*_stdout.bin`, nicht nur `functional_pass`:

```text
State-ABI:
 +0..11  HBI-before: direction/index/stream_counter, 3×u32
 +12     engine_active, u8
 +13..16 engine_mode, u32 (absichtlich unaligned im Capture)
 +17..28 HBI-after: 3×u32
 P88 zusätzlich +29 globalbyte; +30..33 Diagnosebytes
```

Before/After stimmen in allen40 Captures überein. Prozessstart, Playback-TID
und deren `/proc/stat`-Start bleiben konstant. Die Phase-Metadaten zeigen den
Playback-Thread vorhanden, nicht als neu erzeugten Ersatzthread.

| Beobachtung | P86 | P88 |
|---|---|---|
| High-FF, zweimal erfasst | direction0/index13/counter1, active1/mode3 | direction0/index17/counter1, active1/mode3 |
| High-REW, zweimal erfasst | direction1/index13/counter1, active1/mode4 | direction1/index17/counter1, active1/mode4 |
| PLAY danach | direction0/index5/counter1, active1/mode1 | identisch |
| STOP danach | counter0, active0/mode0 | identisch |
| Operator PLAY/STOP FF und REW | jeweils `response=true`, Antwort `j` | jeweils `response=true`, Antwort `j` |

Nach STOP darf der letzte hohe HBI-Index im Speicher stehenbleiben; er ist
bei counter0/Engine0 kein Beweis für weiterlaufendes Highspeed-Playback.

Rücknahme zusätzlich geprüft:

- Baseline und restaurierte Tabellen-/GUI-Captures bytegleich.
- Restaurierte Codecaptures gegen **Original-ELF** neu verglichen, anhand der
  rein textuell gelesenen `dd skip/count`-Ranges in archivierten Scripts:
  P86 B1=20 Bereiche/1.684 B, B2=18/790 B;
  P88 B1=20/2.366 B, B2=20/854 B. Alle stimmen überein.
- Kein archiviertes Remote-Script wurde ausgeführt.

**Widerspruch im Material:** `summary.limits` enthält veraltete Vorabtexte,
etwa „REW64 unverified“ oder noch ungeprüfte PLAY/STOP-Verträge. Die tatsächlich
abgeschlossenen Rohphasen und Operatorantworten widerlegen diese alten
Vorabformulierungen. Sie sind im Prüf-JSON als Provenienz erhalten, werden
aber nicht als aktuelles Ergebnis übernommen.

**Nicht bewiesen:** exakte64,000×/120,000×-Medienzeit pro Wandzeit, Verhalten
aller Discs/Codecs, höhere Stufen oder P89-Erfolg. Die Capture-Uptime-Spannen
bezeichnen Leseintervalle, keine IR-Tastenlatenz oder Durchsatzmessung.
Die Benutzerbestätigung „120× klar erkennbar“ ist ergänzend, nicht die fehlende
instrumentierte Messung.

## 10. Konkrete zusätzliche native Testkandidaten — keine Implementierung

Nur vorhandene Codes, keine geänderten Ratewörter. Bereits bestätigte64/120
müssen nicht allein zur Wiederholung dieser Inventur erneut getestet werden.

| Priorität | Kandidat | Warum sinnvoll | Voraussetzungen / Restunsicherheit |
|---:|---|---|---|
| 1 | **Mode0/Code16 → HBI18: FF192×, REW128×** | Einziger vorhandener schnellerer Eintrag als120 in der geschlossenen Familie; echte Asymmetrie | Sicherer Displaypfad; beide Richtungen/PLAY/STOP separat; Decoder-RM-Erfolg und Zeitratio messen. P89 nur vorbereitet |
| 2 | **Mode0/Code12 → HBI14: ±100×** | Originaldatensatz und BDMV-CLI vorhanden; kein Gerätebeleg geliefert | Nicht DVD-Ordinal12 verwenden; gleiche Display-/Rückwegvoraussetzungen |
| 3 | Mode0/Code10 → HBI12: ±50× | Native Zwischenstufe, nicht nur erfundene Rate | BDMV-Pfad; funktionale Rückkehr gesondert erfassen |
| 4 | Mode0/Code9/13/14 → HBI11/15/16: ±20/10/30× | Nichtmonotone zusätzliche Originalauswahlen zur feineren Bedienung | Bei HBI15/16 Diagnosezweig korrekt einordnen; keine Schutzbits ändern |
| 5 | Mode1/Code1..5 → HBI4..0: ±0,50/0,25/0,13/0,06/0,03× | Neu vollständig erschlossener Slow-Bereich | Eigene Slow-/Text-/Step-Behandlung, Ratequantisierung prüfen |

DVD/VCD/SACD/MPIC-FastSlow oder dynamische SupportedRates zunächst **keine
blinden zusätzlichen Highspeed-Hardwarekandidaten**. Hier wäre der kleinste
weitere Schritt offline: die konkrete Manager-/Command-Vtable aus dem Start-
Producer schließen bzw. die fehlende `IMtkStream_SetSpeed`-Implementierung
bereitstellen. Erst danach kann man Code, HBI und Rate zuverlässig verbinden.

Keine pauschale Rateobergrenze durch neue Guards umgehen. Keine Tabelle
numerisch umdeuten. Kein Design eines neuen Player-Patches ist Bestandteil
dieser Lieferung.

## 11. Abdeckung, offene Punkte und abschließende Entscheidung

| Prüfauftrag | Status |
|---|---|
| Physisches BDMV Fast/Slow/Normal bis HBI-/Video-Sollrate | **Geschlossen**, Gerätebeleg ausgewählter Stufen vorhanden |
| BDAV-Mapper und gemeinsamer HBI-Pfad | **Statisch geschlossen**, Hardware offen |
| Alle drei referenzierten113-Zeilen-Streamtabellen | **Vollständig extrahiert**, unbekannte Flag-Enums markiert |
| Alle HBI0..18, beide Richtungen/Zählerzweige | **Vollständig76 Routen**, Default erklärt |
| Weitere gleiche Tabellen im gesamten ELF | Drei strukturelle Treffer; **kein universeller Ausschluss anderer Formate** |
| Step/Normal/STC/Spezialzeilen | Erfasst und nicht als neue Fast-Raten fehlgezählt |
| Andere Scalar-/Status-/CLI-/Streaming-Wege | Echte getrennte Pfade gefunden und begrenzt; nicht alle dynamischen Ziele geschlossen |
| Weitere eindeutig belegte native128×FF oder >192×FF | **Nicht gefunden im geschlossenen Graphen** |
| Externe Streaming-Implementierung / dynamische Ratevektorwerte | **Offen**, aus dem Eingang nicht zu behaupten |
| Tatsächliche exakte Geschwindigkeit aller Stufen | **Nicht instrumentell gemessen** |

Das Ergebnis liefert **502 dokumentierte Fallzeilen**, nicht502 Modi:
228 HBI-/Streamtypfälle +114 übrige Befehlsdatensätze +12 Scalar-API-Fälle
+148 CLI-Kandidaten. Rohdaten, echte Einheiten, Selektoren, Routen, Flags und
Evidenzgrade bleiben getrennt. Die 13 Fast-Stufen sind deshalb weder nur eine
willkürliche Auditorgrenze noch eine unbelegte universelle Firmwaregrenze:
Sie sind die vollständig nachgewiesene Fast-Menge **dieser** nativen
BDMV/BDAV→HBI→Video-Tabellenfamilie.

**Empfehlung:** Für weitere echte native Highspeed-Stufen zuerst den vorhandenen
asymmetrischen **Code16/HBI18** betrachten, danach100×. Der Nachweis für weitere
Frontends benötigt die konkret benannten dynamischen/externen Kanten; nicht
nochmals zufällige Zahlen im ELF als Speedliste zählen. Aktueller Bestand:
64/120 funktional bestätigt,192FF/128REW original vorgesehen aber ungetestet,
kein zusätzliches vollständig belegtes höheres Preset gefunden.

Aktueller Quellstand, Reproduktion und Hashprüfung: siehe [BUILD.md](../BUILD.md). Die historische Reproduktionsanleitung ist nicht Teil dieses Quellbaums.
