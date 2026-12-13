# Známé chyby

## Provoz se časem slije do kolon a město zůstane bez aut

**Stav:** opraveno

### Příčina

Každé auto provozu jezdilo po uzavřené smyčce vlastní pevnou rychlostí `Speed`
(650–1200). Rychlejší auto vždy dojelo pomalejší, zastavilo se v jeho pásu
(`ObstacleGap`) a od té doby jelo za ním. Nic kolonu znovu nerozdělilo, takže
se po pár minutách auta každé trasy slila do jedné kolony za nejpomalejším autem
a většina města zůstala prázdná. Stejně trvalá kolona vznikla i po každém
zastavení za hráčem.

### Řešení (`BP_TrafficCar`)

Nová funkce `UpdateRouteHeadway` (volá ji `DriveAlongRoute` po
`UpdateObstacleGap`) udržuje rovnoměrné rozestupy, podobně jako se řeší
shlukování autobusů. Auto měří vzdálenost po trase k dalšímu autu na stejné
trase (`RouteGap`) a porovná ji s ideální mezerou `délka trasy / počet aut`.
Když je mezera větší, zrychlí (až `1.5 × Speed`, max `1300`), když je menší,
zpomalí (až `0.6 × Speed`). Cílová rychlost vychází z `CruiseSpeed` místo
`Speed`. Brzdění před překážkou zůstalo beze změny. Vzorec a parametry
(`Traffic Headway`) jsou v `docs/interfaces.md`.

### Ověření (PIE přes Unreal MCP)

- Po startu se rychlosti aut na každé trase sblížily (např. `TrafficRoute_OuterRing_CCW`:
  všech 6 aut `885`, mezery 7 400–12 700 při ideálu 10 028).
- Zátěžový test: auto 0 na vnějším okruhu zastaveno (`Speed = 0`). Všech
  5 dalších aut trasy postupně stálo v koloně 600 za sebou. Po obnovení
  `Speed = 900` byly mezery po ~60 s 4 700–18 600 a po ~120 s 7 200–12 300
  při ideálu 9 628, takže se kolona úplně rozpadla.
- V logu nebyla žádná chyba Blueprintu.

## Auto se po nárazu nemůže rozjet ani vycouvat

**Stav:** opraveno

### Příčiny

1. Unreal při samotné rotaci (`AddActorLocalRotation` bez posunu) neprovádí
   sweep – otočení u překážky kolizi vůbec nekontrolovalo.
2. Kolize karoserie byla konvexní obal, který se zaklínil do zkosených
   konvexních kolizí budov (`Large_Building2` apod.).
3. Auto nemělo gravitaci ani pevnou výšku, vyjíždělo na obrubníky (z 32 → 42,5)
   a dotýkalo se kolize silnic.
4. Auto se otáčelo kolem středu – stojící bokem u zdi se nemohlo natočit pryč.
5. Rychlost natočení závisela jen na rychlosti auta – stojící u zdi nešlo
   zatočit vůbec.

### Řešení (`BP_SportsCarPawn`)

- **Kolize karoserie** (`SM_SportsCar_Body`): jediný box 187 × 392 × 89 cm se
  středem (0, −6,5, 74,5) v prostoru meshe, spodní hrana 30 cm nad počátkem –
  nízké obrubníky a tráva se ignorují.
- **Pevná výška a rovina pohybu** (`InitDriveHeight`, volá se při prvním
  Ticku): auto se nastaví na `DriveHeightZ = 42.5` a `CarMovement` dostane
  plane constraint (normála Z), takže auto nikdy nemění výšku.
- **`UpdateDriving(DeltaSeconds)`** – celé řízení z `EventTick`:
  - plyn přes `AddMovementInput`,
  - natočení `steer × 100 × faktor × dt`; faktor je rychlost/500 (−1…1), ale
    při plynu nejméně `MinSteerFactor` (0,5) → **auto zatáčí i stojící u zdi**,
  - `ApplySteering` rozdělí natočení na kroky ≤ 2° (funguje i při nízkém FPS),
  - detekce zaseknutí a vyproštění (viz níže).
- **`TryRotateYaw`** zkusí natočení postupně kolem **zadní nápravy**
  (`RearAxleOffset = 120`), **přední nápravy** (`FrontAxleOffset = 118`) a
  středu. U každé varianty `TryPoseWithBackoff` otestuje box v nové poloze
  a když narazí, zkusí auto odsunout od překážky po krocích 3/5/7/10 cm ve
  směru normály zasažené plochy. Natočení se provede jen do volné polohy.
- **`CarBoxBlocked(TestLocation, TestRotation, Inflate)`** – `BoxTraceByProfile`
  se stejným boxem jako kolize karoserie (`Inflate` = tolerance v cm), vrací
  `Blocked` a vodorovnou normálu zásahu `PushDir`.
- **Vyproštění:** když hráč drží plyn a auto se 0,4 s nevzdálí o víc než 5 cm:
  - je-li zablokované vpřed i vzad (`IsTrapped`) → `Unstick` najde nejbližší
    volné místo (do ~1 m, 12 směrů),
  - jinak při zatáčení `BackOff` couvne o 15/30/45 cm proti směru plynu,
  - opakuje-li se to 3× na stejném místě (do 50 cm) → `Unstick` s 3× větším
    okruhem (do ~3 m).
  Při jízdě rovně čelně do zdi bez zatáčení se nic neděje (žádné cukání).

### Ověření (PIE přes Unreal MCP, skriptované řízení)

Pro testy má auto ladicí vstup `bDebugDrive` / `DebugThrottle` / `DebugSteer`
(kategorie Debug, výchozí vypnuto) – skript přes něj řídí auto místo klávesnice.

- 10 problémových pozic (3 nahlášené hráčem + čelní a šikmé nárazy do budov
  a plotu, roh plot/budova) × 4 kombinace plyn/couvání × vlevo/vpravo:
  0 zaseknutí při běžném FPS i při ~3 FPS.
- Náhodné řízení po mapě 60–90 s a 25 s v nejužší kapse pod převisem
  `Large_Building2`: nejdelší zastavení 0,6 s (jen při jízdě rovně do zdi),
  výška auta stále 42,5.

Původní popis:

Auto se může při zatáčení u plotu nebo jiné překážky zaklínit tak, že přestane
reagovat na pohyb dopředu i dozadu. Vstup z klávesnice a `FloatingPawnMovement`
přitom zůstávají aktivní.

Příčinou je kolize tvořená jedním velkým konvexním hullem celého mesh těla.
Blueprint navíc každý Tick ručně otáčí celý Actor přes
`AddActorLocalRotation`. Při otáčení u překážky se hull může dostat dovnitř její
kolize a pohybový komponent už penetraci nedokáže vyřešit. Při diagnostice bylo
auto přibližně 20 cm uvnitř kolize plotu.

Navržená oprava:

- použít mírně menší samostatný `BoxCollision` jako root a `UpdatedComponent`
  pohybu,
- vypnout kolizi na vizuálním mesh těle,
- omezit otáčení auta na místě nebo otáčení předem kontrolovat proti kolizi.

Marker `BPC_ScorePenaltyObstacle` problém nezpůsobuje, protože nemá vlastní
kolizní geometrii.

## Rychlost nárazu neovlivňuje odečet bodů

**Stav:** opraveno

### Řešení

- `BP_DeliveryManager.ApplyCollisionPenalty` místo pevné `CollisionPenalty`
  počítá penalizaci lineárně podle rychlosti nárazu mezi `MinCollisionPenalty`
  (10) a `MaxCollisionPenalty` (60). Maxima se dosáhne při `MaxPenaltySpeed`
  (2000). Minimální rychlost 300 i cooldown 0,75 s zůstaly. Vzorec je v
  `docs/interfaces.md`.
- Při testování se ukázala druhá příčina. `GetVelocity` uvnitř `EventHit` vracel
  rychlost, kterou pohyb v daném snímku teprve zamýšlí. U auta, které stojí u zdi
  a drží plyn, to bylo asi 600 při každém snímku, takže body ubývaly každých
  0,75 s. Ze 122 bodů tak po jednom nárazu zbyly 4. Klouzání podél zdi při plné
  rychlosti se navíc počítalo jako čelní náraz. `BP_SportsCarPawn` teď ukládá
  `PreHitVelocity` na začátku `EventTick` a jako `ImpactSpeed` používá
  `|PreHitVelocity · HitNormal|`.

### Ověření (PIE přes Unreal MCP, skriptované řízení)

- Dočasný výpis `ImpactSpeed` při najetí do budovy z 1000 jednotek: před opravou
  1400 a pak trvale asi 600 při každém snímku tlačení, po opravě 1200–1350 a pak
  jen 0–36.
- Plná rychlost do budovy: 326 → 290 (−36). Dalších 5 s tlačení s plným plynem
  skóre nezměnilo a `LastCollisionPenaltyTime` zůstal stejný.
- Pomalejší najetí (plyn 0,2, náraz asi 600): 290 → 271 (−19).
- Při jízdě mezi body se v logu neobjevila žádná runtime chyba Blueprintu.

### Původní popis

Při každém platném nárazu se odečte vždy přesně `25` bodů bez ohledu na rychlost
auta nebo sílu nárazu. Slabý náraz nad minimálním limitem a velmi silný náraz
tak mají stejný dopad na skóre.

`BP_SportsCarPawn` předává do `ApplyCollisionPenalty` hodnotu `ImpactSpeed`, ale
`BP_DeliveryManager` ji používá pouze pro kontrolu minimální rychlosti. Samotný
odečet následně používá pevnou proměnnou `CollisionPenalty = 25`.

Navržená oprava:

- rozdělit nárazy podle rychlosti do několika pásem nebo použít výpočet s
  editovatelným koeficientem,
- ponechat minimální rychlost, pod kterou se body neodečítají,
- výslednou penalizaci omezit minimální a maximální hodnotou pro snadné
  balancování,
- zachovat stávající cooldown, aby jedna nehoda nespouštěla několik odečtů.
