# Tiny Delivery – názvy a rozhraní

## Konvence názvů

- `BP_` – gameplay a world Blueprinty
- `WBP_` – UI widgety
- `BPI_` – Blueprint interfaces
- `E_` – enumy
- `S_` – struktury
- `DT_` – data tables
- `L_` – mapy

## Hlavní menu

`GameDefaultMap` je `/Game/Levels/L_MainMenu`; `EditorStartupMap` zůstává
`L_DeliveryTown` pro úpravy hry. Mapa menu má vlastní
`BP_MainMenuGameMode` bez hráčova pawna. Při `BeginPlay` vytvoří
`WBP_MainMenu`, který přepne vstup do UI režimu a zobrazí kurzor.
Tlačítko `Btn_Play` otevře `L_DeliveryTown`, kde se použije dosavadní
`BP_DeliveryGameMode` a `WBP_DeliveryHUD`. Vedle něj je `Btn_Quit` s textem
„UKONČIT HRU“; jeho `OnClicked` volá `QuitGame` s volbou `Quit`, která v
samostatné hře zavře aplikaci. Menu zároveň ukazuje stručné
ovládání (`WASD`/šipky, levý Shift a E pro klakson). Případná budoucí nápověda a nastavení
hlasitosti patří do menu widgetu, nikoli do gameplay manageru.

`WBP_MainMenu` obsahuje `Slider_Volume` s rozsahem 0–1 a vedle něj
zobrazuje aktuální hlasitost v procentech. Nula vypne zvuk.
Volba `Combo_FPS` nabízí 30, 60, 120, 144, 160 FPS a režim bez limitu.
Výchozí limit je 60 FPS. `BP_DeliveryGameInstance` ukládá `MaxFPS` do
`BP_DeliverySaveGame` a při startu nastaví limit přes `GameUserSettings`.
Obě mapy jsou uvedené v `MapsToCook`, aby tlačítka pro přechod mezi menu
a hrou fungovala i v zabalené hře.

`Combo_Vehicle` nabízí sportovní auto, autobus a prodejní vozík. Modely
jsou umístěné ve scéně `L_MainMenu`; menu podle volby zobrazuje právě
vybrané vozidlo. Panel menu je vlevo, aby náhled nezakrýval.
Náhled vozíku stojí v jízdním pruhu a jeho delší osa míří podél silnice.
`Txt_VehicleStats` při změně volby ukazuje přibližnou maximální
rychlost v km/h a charakter rozjezdu. `WBP_MainMenu` uloží vybraný index
(`0` sportovní auto, `1` autobus, `2` vozík) do
`BP_DeliveryGameInstance.SelectedVehicleIndex`. Při novém otevření menu se
volba vrátí na sportovní auto. `BP_DeliveryGameMode.SelectPlayerVehicle`
před vytvořením HUDu nahradí výchozí pawn vybraným child Blueprintem.
Výběr trvá jen během aktuálního spuštění hry a po restartu úrovně zůstává
zachovaný.

`BP_BusPawn` a `BP_VendorCartPawn` dědí gameplay funkce z
`BP_SportsCarPawn`, proto fungují stávající casty v HUDu a doručovacích
bodech. Pohyb používá skrytý kolizní mesh původního auta; viditelné modely
jsou samostatné komponenty bez kolize. Jejich velikost se proto nemusí
shodovat přesně s kolizním tvarem. Autobus má `MaxSpeed = 850 cm/s` a
`Acceleration = 900 cm/s²`, vozík `1050` a `1300`, sportovní auto zachovává
`1400` a `1800`. Kamery variant mají vlastní délku ramene a jsou natočené
za vozidlo.
Viditelný mesh vozíku je výškově zarovnaný s kolizním tělem, aby kola
nezapadala do vozovky. `WBP_DeliveryHUD.UpdateNavigation` nejprve ověřuje
platnost hráčova pawna; během výměny vozidla tak nepřistupuje k prázdné
referenci.

`Combo_GameMode` nabízí `Volná jízda` (výchozí volba) a
`Zkracující se čas`. Výběr se pro aktuální spuštění hry drží v
`BP_DeliveryGameInstance.bProgressiveMode` a `BP_DeliveryManager` jej čte při
vytváření každé objednávky. Při novém otevření hlavního menu se volba vrací
na `Volná jízda`.

## Pauza během hry

`BP_SportsCarPawn` na ESC vytvoří `WBP_PauseMenu` nad herním levelem,
pozastaví hru, zobrazí kurzor a přepne vstup do režimu Game and UI.
Widget ukazuje stručné ovládání. Tlačítko Pokračovat nebo další ESC hru
odpozastaví, skryje widget a vrátí vstup do hry. Tlačítko Hlavní menu
nejprve odpozastaví hru a poté otevře `/Game/Levels/L_MainMenu`.

## Reakce traktorů na klakson

`BP_TractorModel` po zatroubení v dosahu `HornReactionRadius` čeká náhodně
`HornReactionDelayMin` až `HornReactionDelayMax` sekund a spustí animaci
převrácení se zvukem. Po `HornReturnDelay` sekundách od začátku převrácení
se stejná rotace přehraje opačně do výchozí polohy. Výchozí hodnota
`HornReturnDelay` je `60` sekund; je editovatelná u každé instance v mapě
v kategorii `Horn Reaction`. Během čekání, převrácení i návratu se další
reakce na klakson ignoruje. Po úplném návratu může traktor reagovat znovu.

Při prvním převrácení v jednom běhu hry se po dohrání třísekundového zvuku
`tractor-tipping-cars` přehraje také `cars-tipping-burak-hlaska`. Další
převrácení už hlášku nespustí. Jednorázový příznak drží
`BP_DeliveryManager.bFirstTractorTipTriggered`, takže nová hra jej vynuluje.

## Audio

`BP_DeliveryGameInstance` drží `MasterVolume`, ukládá jej do existujícího
`BP_DeliverySaveGame` ve slotu `DeliverySave` a používá
`SMix_GameVolume` pro změnu hlasitosti hlavní třídy zvuku. Výchozí hodnota
nové i starší uložené hry je 1. `BP_SportsCarPawn` přehrává smyčku
`engine-idle` přes `EngineAudio` při stání i jízdě. Funkce
`UpdateEngineAudio` každý snímek mění rychlost přehrávání podle délky
`CarMovement.Velocity`: rychlost 0–2200 cm/s mapuje na násobitel 0,9–1,8
a změnu vyhlazuje pomocí `FInterpTo` (rychlost 4). `WBP_DeliveryHUD`
přehrává `reward` při převzetí a doručení, `car-crash` při odečtu bodů,
`car-horn` při selhání objednávky a `nitro-activation` při přechodu nitra
do aktivního stavu. Hlasitosti efektů jsou nižší než výchozí hlasitost a
podléhají stejnému nastavení v menu. Hráč stiskem E přehraje jednorázově
`car-horn` z `BP_SportsCarPawn`.

## Delivery gameplay

Gameplay stav vlastní `BP_DeliveryManager`. Mapa pouze hlásí interakce s doručovacími body a UI pouze zobrazuje data, která manager poskytne.

`BP_DeliveryPoint` používá jediný `OnComponentBeginOverlap` na `PickupTrigger`,
odfiltruje jiné aktéry než hráčovo vozidlo a platný manager ověří přes
`Is Valid` před předáním bodu do `PickupPackage` a `CompleteOrder`. Nepoužívá
paralelní `ActorBeginOverlap` ani `EventTick`.

Manager poskytuje funkce:

- `CreateOrder`
- `PickupPackage(PickupPoint)` – přijme pouze aktivní pickup ve stavu `WaitingForPickup`, přepne objednávku na `Delivering` a aktivuje delivery marker
- `CompleteOrder(DeliveryPoint)` – přijme pouze skutečný delivery point aktivní objednávky ve stavu `Delivering`, přičte `BaseReward` právě jednou, zvýší počet doručení, deaktivuje oba body, vynuluje čas a stav objednávky a po dvousekundové prodlevě zavolá `CreateOrder`
- `FailOrder` – pouze u aktivní objednávky zastaví timer, deaktivuje pickup i delivery point, nastaví `TimeRemaining` na `0`, stav na `Failed`, zruší aktivní objednávku a vyvolá `TimeChanged(0)` a `OrderFailed()`
- `UpdateDeliveryTimer` – jednou za sekundu snižuje `TimeRemaining` pouze ve stavu `Delivering`, hodnotu omezí minimálně na `0` a na nule zavolá `FailOrder`

Manager vlastní:

- `CurrentOrder` (`S_DeliveryOrder`)
- `DeliveryPoints` (pole instancí `BP_DeliveryPoint` načtených z mapy)
- `CurrentScore`
- `CompletedDeliveries`
- `bHasActiveOrder`

Při vytvoření objednávky se čas počítá z přibližné silniční vzdálenosti, ne
jen ze vzdálenosti vzdušnou čarou:

`clamp(TurnBufferSeconds + ((abs(ΔX) + abs(ΔY)) / 1000) * SecondsPer1000Units * RouteDetourMultiplier, MinimumDeliveryTime, MaximumDeliveryTime)`

Výpočet probíhá v těchto krocích:

1. `abs(ΔX) + abs(ΔY)` sečte potřebný pohyb v osách X a Y. Jde o Manhattan
   vzdálenost, která lépe odpovídá pravoúhlé uliční síti než přímá vzdálenost
   vzdušnou čarou. Body na opačných stranách bloku proto nedostanou nereálně
   krátký čas jen proto, že jsou geometricky blízko.
2. Výsledek se vydělí `1000`, aby se délka trasy převedla na lépe nastavitelné
   úseky po 1000 Unreal jednotkách.
3. `SecondsPer1000Units` určuje základní počet sekund přidělený na každý takový
   úsek.
4. `RouteDetourMultiplier` přidává procentuální rezervu na skutečnou trasu,
   která může být delší kvůli blokům, křižovatkám nebo nemožnosti jet přímo.
5. `TurnBufferSeconds` přidává pevnou rezervu na rozjezd, brzdění, zatáčení a
   manipulaci u pickup a delivery bodu.
6. `clamp` nakonec omezí výsledek mezi `MinimumDeliveryTime` a
   `MaximumDeliveryTime`, aby krátké trasy nebyly triviální a dlouhé nebyly
   nesplnitelné.

Příklad: pro rozdíl `ΔX = 2490` a `ΔY = 3030` je Manhattan vzdálenost `5520`.
S výchozími hodnotami vyjde čas
`12 + (5520 / 1000) * 5 * 1.25 = 46.5` sekundy. Tato hodnota už leží mezi
minimem a maximem, takže ji `clamp` nezmění. HUD ji zobrazuje zaokrouhlenou na
celé sekundy, ale `CurrentOrder` uchovává přesnou desetinnou hodnotu.

Všechny balanční hodnoty jsou editovatelné v `BP_DeliveryManager` v kategorii
`Delivery Balance`:

- `MinimumDeliveryTime = 30` – nejkratší povolený čas zakázky,
- `MaximumDeliveryTime = 120` – nejdelší povolený čas zakázky,
- `SecondsPer1000Units = 5` – základní čas podle délky,
- `TurnBufferSeconds = 12` – pevná časová rezerva,
- `RouteDetourMultiplier = 1.25` – násobek pro objížďky; `1.25` znamená
  navýšení vzdálenostní části času o 25 %.

Ve volném režimu zůstává uvedený výpočet a minimum `30 s` stejné bez ohledu
na počet doručení. Ve zkracovacím režimu se čas určuje takto:

`clamp(TurnBufferSeconds + RouteTime − ProgressiveSecondsPerDelivery × CompletedDeliveries, ProgressiveMinimumTime, MaximumDeliveryTime)`

`ProgressiveSecondsPerDelivery = 6 s` a `ProgressiveMinimumTime = 15 s` jsou
editovatelné u manageru v kategorii `Delivery Balance`. Po dosažení minima
má hráč na doručení 15 sekund; zkracování už se nezastaví na minimu volného
režimu 30 sekund.

`CurrentScore` začíná při nové hře na `0`. Jediné platné dokončení objednávky
přičte odměnu právě jednou a následně vyvolá `ScoreChanged(NewScore)` s už
uloženou výslednou hodnotou. Odměna za objednávku se počítá jako:

`BaseReward + round(TimeRemaining * BonusPerRemainingSecond)`

`Base Reward` má výchozí hodnotu `100` a `BonusPerRemainingSecond` hodnotu `2`.
Obě proměnné jsou editovatelné v `BP_DeliveryManager` v kategorii
`Score Balance`. Rychlejší doručení stejné trasy tak přinese více bodů; například
při `49` zbývajících sekundách je odměna `100 + 49 * 2 = 198`. Výpočet proběhne
jen v úspěšné větvi `CompleteOrder`, takže opakovaný overlap starého cíle bonus
znovu nepřičte.

### Penalizované překážky

Budova, strom, plot nebo jiný objekt se zapojí do kolizní penalizace přidáním
Actor Componentu `/Game/Blueprints/Components/BPC_ScorePenaltyObstacle`.
Komponent funguje jako marker: objekt bez něj skóre nemění, objekt s ním je pro
penalizaci relevantní. Díky tomu není nutné vytvářet zvláštní Blueprint třídu
pro každý typ překážky. Objekt musí zároveň používat blokující kolizi, aby na
vozidle vznikl `EventHit`.

V `L_DeliveryTown` je marker přidaný na všech aktuálně pojmenovaných budovách,
plotech a stromech (63 aktérů). Nově vložené překážky je potřeba označit stejně.

`BP_SportsCarPawn` při `EventHit` hledá na zasaženém aktérovi komponent
`BPC_ScorePenaltyObstacle`. Pokud jej najde, spočítá rychlost nárazu jako
složku rychlosti kolmou na zasažený povrch:

```
ImpactSpeed = |PreHitVelocity · HitNormal|
```

`PreHitVelocity` (kategorie `Collision`) se ukládá z `GetVelocity` na začátku
`EventTick`, tedy před pohybem v daném snímku. Je to skutečná rychlost auta
těsně před nárazem. `GetVelocity` přímo v `EventHit` nejde použít, protože vrací
rychlost, kterou pohyb v tom snímku teprve zamýšlí. U auta, které stojí u zdi a
drží plyn, to bylo asi 600 při každém snímku, a body se tak strhávaly každých
0,75 s. Kolmá složka zároveň zajistí, že klouzání podél zdi nebo plotu se nepočítá
jako čelní náraz. Pak pawn zavolá
`BP_DeliveryManager.ApplyCollisionPenalty(ImpactSpeed)`.

Manager používá v kategorii `Score Balance` tyto editovatelné hodnoty:

- `MinimumPenaltySpeed = 300` Unreal jednotek/s (přibližně `10,8 km/h`) – slabší
  dotyky se ignorují,
- `MaxPenaltySpeed = 2000` – rychlost, od které se odečítá maximální penalizace,
- `MinCollisionPenalty = 10` – penalizace při nárazu rychlostí `MinimumPenaltySpeed`,
- `MaxCollisionPenalty = 60` – penalizace při nárazu rychlostí `MaxPenaltySpeed`
  a vyšší,
- `CollisionPenaltyCooldown = 0,75 s` – minimální odstup mezi dvěma platnými
  penalizacemi.

Výše penalizace roste lineárně s rychlostí nárazu:

```
Alpha   = MapRangeClamped(ImpactSpeed, MinimumPenaltySpeed, MaxPenaltySpeed, 0, 1)
Penalty = round(Lerp(MinCollisionPenalty, MaxCollisionPenalty, Alpha))
```

Při výchozích hodnotách stojí náraz rychlostí 600 asi 19 bodů, čelní náraz při
plné rychlosti 1400 asi 42 bodů a náraz s nitrem (nad 2000) 60 bodů.

Penalizace se uplatní pouze během aktivní objednávky. Výsledek se ořízne na
minimum `0` a při skutečné změně skóre se vyvolá `ScoreChanged(NewScore)`, takže
HUD okamžitě zobrazí novou hodnotu. Manager ukládá `LastCollisionPenaltyTime`
podle herního času a další hit přijme až po uplynutí cooldownu. Čas posledního
nárazu se aktualizuje pouze tehdy, když byly body skutečně odečteny; opakované
hit eventy jednoho kontaktu proto nemohou odečítat body každý frame.

Pro napojení mapy a HUD manager vyvolává event dispatchery:

- `OrderCreated(Order: S_DeliveryOrder)` – jednou po vytvoření a aktivaci pickup markeru
- `PackagePickedUp(Order: S_DeliveryOrder)` – jednou po platném převzetí a aktivaci delivery markeru
- `OrderCompleted(CompletedDeliveries: int)` – jednou po platném doručení a zvýšení počtu zásilek
- `OrderFailed()` – jednou při platném selhání aktivní objednávky
- `ScoreChanged(NewScore: int)` – po změně skóre při platném doručení nebo kolizní penalizaci
- `TimeChanged(SecondsRemaining: int)` – po vytvoření objednávky a při každém kroku časovače; HUD hodnotu před vyzvednutím záměrně skryje, časovač se spustí až po platném převzetí a ruší se při dokončení i selhání

Po vypršení času se nová objednávka automaticky nevytváří. `bHasActiveOrder`
zůstane `false` a `CurrentOrder.State` zůstane `Failed`, takže pozdní overlap na
původním delivery pointu nemůže objednávku dokončit ani změnit skóre.

Po `OrderFailed` HUD zobrazí a zaměří tlačítko `Btn_Restart` s textem
`NOVÁ HRA`, zapne kurzor a přepne vstup do UI režimu. Tlačítko znovu otevře
`L_DeliveryTown`; nový level proto vytvoří čistou instanci manageru, vozidla i
HUDu a obnoví výchozí skóre `0`, počet zásilek `0` a novou objednávku s časem
vypočteným podle nové trasy. Před otevřením levelu a znovu při `EventConstruct` HUD skryje kurzor,
vyprázdní starý vstup a nastaví `Game Only`, aby nové vozidlo po restartu znovu
přijímalo ovládání. Při `OrderCreated` je tlačítko opět skryté.

Při `OrderFailed` se zároveň zobrazí uprostřed obrazovky panel
`EndScreen_Background`. `HandleOrderFailed` načte z `BP_DeliveryManager`
aktuální `CurrentScore` a `CompletedDeliveries` a zapíše je do
`Txt_FinalScore` a `Txt_FinalDeliveries`. Aktuální skóre potom předá do
`BP_DeliveryGameInstance.RegisterScore`. Funkce zvýší `SessionHighScore` pouze
tehdy, když je nové skóre vyšší, a HUD zobrazí výslednou hodnotu v
`Txt_HighScore` jako `Rekord: N`.

`BP_DeliveryGameInstance` je nastavený jako projektový `GameInstance`, takže
`SessionHighScore` přežije `NOVÁ HRA` i `OpenLevel` během stejného spuštění
hry.

Rekord se ukládá na disk přes `BP_DeliverySaveGame` (`Blueprints/Core`,
proměnná `HighScore`) do slotu `SaveSlotName = "DeliverySave"`, uživatel `0`
(soubor `Saved/SaveGames/DeliverySave.sav`). Logika je v
`BP_DeliveryGameInstance`:

- `Event Init` → `LoadHighScore` – pokud slot existuje, načte ho, uloží
  referenci do `SaveGameRef` a nastaví `SessionHighScore = HighScore`; jinak
  (nebo při neplatném obsahu slotu) zavolá `CreateNewSave`.
- `CreateNewSave` – vytvoří nový `BP_DeliverySaveGame` s aktuálním
  `SessionHighScore`, uloží ho do `SaveGameRef` a zapíše do slotu.
- `RegisterScore(Score)` – jen když `Score > SessionHighScore`, nastaví nový
  rekord a zavolá `SaveHighScore`, která zapíše `HighScore` do slotu. Horší
  výsledek soubor nepřepisuje.

Pro reset rekordu stačí smazat `Saved/SaveGames/DeliverySave.sav`.

`Btn_Restart` je součástí panelu a zachovává stávající čisté načtení mapy.
`HandleOrderCreated` panel skryje, takže běžný start ani nová hra nezobrazují
starý výsledek.

## Dočasný jednoduchý HUD

`WBP_DeliveryHUD` má na tmavém poloprůhledném panelu vyhrazené řádky pro
stav/cíl, čas, skóre a počet dokončených zásilek. `BP_DeliveryGameMode` jej při
`BeginPlay` vytvoří a přidá do viewportu právě jednou. Widget při
`EventConstruct` jednou najde `BP_DeliveryManager`, načte výchozí hodnoty a
naváže handlery na `OrderCreated`, `PackagePickedUp`, `OrderCompleted`,
`OrderFailed`, `ScoreChanged` a `TimeChanged`; průběžný `EventTick` už nepoužívá. Stavový text
ukazuje instrukci k vyzvednutí nebo doručení a krátkou zprávu po dokončení či
selhání. `Txt_Time` zobrazuje `SecondsRemaining` jako celé sekundy a při
čekání na vyzvednutí ukazuje `Čas: --`, aby hráč předem neznal přidělený čas.
`HandleOrderCreated` zobrazení času vypne a `HandlePackagePickedUp` jej zapne a
okamžitě předá počáteční `Order.TimeRemaining` do `HandleTimeChanged`. Následné
hodnoty přicházejí z gameplay timeru přes `TimeChanged`; po vytvoření další
objednávky se údaj znovu skryje. HUD čas sám nepočítá.

Nahoře uprostřed obrazovky je `PB_TimeRemaining`, který se zobrazí až po
vyzvednutí zásilky. `HandlePackagePickedUp` uloží počáteční `TimeLimit` do
`ActiveDeliveryTime` a `HandleTimeChanged` nastavuje šířku baru podle podílu
`SecondsRemaining / ActiveDeliveryTime`. Bar je zelený nad `60 %`, oranžový
mezi `20–60 %` a červený při `20 %` nebo méně. Před vyzvednutím, po dokončení
a po selhání je bar skrytý; restart proto začíná bez starého varovného stavu.

`HandleScoreChanged` kromě aktualizace `Txt_Score` porovná nové skóre s hodnotou
`PreviousScore`. Kladný rozdíl zobrazí v `Txt_ScoreFeedback` zeleně jako
`+N bodů`, záporný rozdíl červeně jako `-N bodů`. Text je ukotvený nahoře
uprostřed obrazovky těsně pod `PB_TimeRemaining`. Zpráva se skryje po `1,25 s`
přes `HideScoreFeedback`. Opakované volání stejného timeru obnoví jeho čas,
takže se několik rychlých změn nepřekrývá a vždy zůstane vidět poslední změna.

### Navigace k cíli

`WBP_DeliveryHUD` zobrazuje pod autem panel `Nav_Background` se směrovou
šipkou se stopkou `Txt_NavArrow` a textem `Txt_NavInfo` (fáze objednávky a přímá
vzdálenost v metrech). `StartNavigationTimer` při vytvoření HUDu spustí
`UpdateNavigation` každých 0,1 s. Funkce čte aktivní bod z
`BP_DeliveryManager.CurrentOrder`: před vyzvednutím `PickupPoint`, potom
`DeliveryPoint`. Šipka se otáčí vůči směru jízdy auta (lokální osa +Y),
takže při cíli přímo vpředu míří vzhůru. Do 20 m od cíle se šipka skryje,
text vzdálenosti zůstává; pokud není aktivní objednávka, skryje se celý
panel. Barvy odpovídají skutečným markerům: pickup je růžový/fialový,
delivery modrý. Vzdálenost je vzdušnou čarou, nikoli délka trasy po
silnicích.

### Nitro

Nitro vlastní `BP_SportsCarPawn` (kategorie proměnných `Nitro`). `EventTick`
volá `UpdateNitro(DeltaSeconds)` před `UpdateDriving`; při prvním volání
`InitNitro` uloží výchozí `MaxSpeed` a `Acceleration` z `CarMovement`, FOV
kamery a délku ramene kamery.

- Vstupní akce `Nitro` (levý Shift) nastavuje `bNitroHeld` při stisku a puštění.
- `NitroAmount` (0–1, start `0.3`) se mimo boost nabíjí, když dopředná rychlost
  dosáhne `NitroChargeMinSpeed = 900`:
  `NitroChargeRate (0.08) × dt × rychlost / BaseMaxSpeed`, tj. při plné
  rychlosti asi 12 s na plný bar.
- Boost (`bNitroActive`) běží při podrženém Shiftu a plynu nad `0.1`. Spustí se
  jen od `NitroMinToStart = 0.05` a vybíjí bar rychlostí
  `NitroDrainRate = 0.28`/s (plný bar asi 3,6 s). Po vyčerpání se
  `bNitroHeld` vynuluje, takže další boost potřebuje nový stisk Shiftu.
- Plynulost zajišťuje `NitroBlend` (0–1) přes `FInterpTo` k 1 při boostu
  (`NitroBlendInSpeed = 3`) a k 0 po něm (`NitroBlendOutSpeed = 1.5`):
  - `MaxSpeed = BaseMaxSpeed × lerp(1, NitroSpeedMultiplier = 1.6, NitroBlend)`
  - `Acceleration = BaseAcceleration × lerp(1, NitroAccelMultiplier = 2.2, NitroBlend)`
  - `FieldOfView = BaseFOV + NitroFOVBoost (15) × NitroBlend`
  - `TargetArmLength = BaseArmLength + NitroArmBoost (60) × NitroBlend`
- Dispatcher `NitroChanged(Amount: float, bActive: bool)` se vyvolá, jen když se
  `NitroAmount` změní o víc než `0.0005` nebo se přepne `bNitroActive`.
- V režimu `bDebugDrive` `UpdateNitro` použije `DebugThrottle`, takže lze nitro
  testovat skriptem.

`WBP_DeliveryHUD` na konci `EventConstruct` volá `BindNitroBar`: přetypuje
`GetOwningPlayerPawn` na `BP_SportsCarPawn`, naváže `HandleNitroChanged` na
`NitroChanged` a hned zobrazí počáteční hodnotu. Vlevo uprostřed obrazovky je
panel `Nitro_Background` s popiskem `N2O` a svislým `PB_Nitro`
(`BottomToTop`), který je modrý a během boostu světle tyrkysový. HUD nitro
sám nepočítá.

`S_DeliveryOrder` používá pro `PickupPoint` a `DeliveryPoint` obecnou referenci na `Actor`; za běhu je `CreateOrder` plní instancemi `BP_DeliveryPoint`. Po dokončení se objednávka přepne na `Inactive`, vynuluje čas a odměnu a ponechá reference na právě deaktivované body do okamžiku, kdy je po dvousekundové prodlevě přepíše další `CreateOrder`.

## Easter egg: brána Hogwarts

`BP_HogwartsGate` (`Blueprints/EasterEgg`) je čistě dekorace bez logiky:
kamenné pilíře, oblouk se zlatým nápisem `HOGWARTS` a dvě špičky. Stojí na
západním okraji mapy u `Y = 2500`, kde z vnějšího okruhu vede odbočka a
krátká silnice přes okraj podlahy.

Hraniční zdi kolem města zůstávají. Jedinou výjimkou je mezera v západní zdi
(`Boundary_South_A/B`) právě v místě brány. Za okrajem podlahy auto jede dál
ve stejné výšce (pohyb je zamčený na rovinu `DriveHeightZ`), pod ním nic není
a vypadá to, že letí. Zpátky do města se dá vrátit jen branou.

## Provoz

Provoz tvoří dva Blueprinty v `Blueprints/Traffic`. Herní stav nemění a s
`BP_DeliveryManager` nekomunikují.

`BP_TrafficRoute` drží `RouteSpline` a sám nic nedělá. Trasa se zadává jako
pole rohů `RoutePoints` (lokální souřadnice, kategorie `Traffic Route`) a
`CornerRadius` (výchozí `600`). Construction script (`BuildRoute`) z rohů
postaví uzavřenou smyčku: rovné úseky mezi rohy a v každém rohu oblouk o
poloměru `CornerRadius` (zmenšeném na polovinu kratší sousední strany). Body
spline se proto ručně neupravují, mění se jen `RoutePoints`. Actor leží ve
výšce `Z = 42.5` (stejně jako `DriveHeightZ` hráčova auta) a střed jízdního pruhu je
`150` od středu silnice na pravé straně ve směru jízdy (asfalt má středovou čáru v `0`, žluté krajnice v `±300` a obrubník v `±475`; vnější okruh má body v `±7350`).

`BP_TrafficCar` je základ všech vozidel provozu. Root je `CarBox`
(`BlockAllDynamic`), pod ním `VehicleMesh` bez kolize. Obsahuje
`BPC_ScorePenaltyObstacle`, takže náraz hráče do auta penalizuje stejně jako
jiné překážky. `EventBeginPlay` nastaví `CurrentSpeed = Speed` a uloží
všechna vozidla provozu do `OtherCars`. Zároveň nastaví `Priority` na náhodné
číslo 0–1. `EventTick` volá `DriveAlongRoute`:

1. `UpdateObstacleGap` projde `OtherCars` a hráčův pawn (`GetPlayerPawn(0)`)
   a pro každého zavolá `ConsiderObstacle`. Překážka je actor, který je před
   autem (`dot(delta, forward) > 0`), bočně blíž než `DetectHalfWidth` a
   blíž než dosavadní minimum. Výsledek je `ObstacleGap` (vzdálenost středů
   ve směru jízdy, bez překážky `DetectDistance + 1`).
   Pokud je překážkou jiné auto provozu a obě auta mají jedno druhé ve svém
   pásu (např. na místě napojení tras), čeká jen auto s nižší `Priority`.
   Druhé auto (`GetTrafficPriority`) pokračuje, takže se nečekají navzájem.
   Hráč má vždy přednost.
2. `UpdateRouteHeadway` spočítá `CruiseSpeed`, aby auta na trase držela
   rovnoměrné rozestupy (viz Rozestupy na trase níže).
3. Cílová rychlost je `CruiseSpeed * MapRangeClamped(ObstacleGap, StopDistance,
   DetectDistance, 0, 1)`. Od `DetectDistance` auto zpomaluje, na
   `StopDistance` stojí, a když překážka zmizí, zase se rozjede.
4. `CurrentSpeed` se k cíli blíží `FInterpToConstant`, při brzdění rychlostí
   `BrakeDeceleration`, při rozjezdu `Acceleration`.
5. `DistanceAlongRoute` se posune o `CurrentSpeed * DeltaSeconds`, na konci
   smyčky pokračuje od začátku (modulo délka spline) a `SnapToRoute` nastaví
   polohu a yaw podle spline. Pohyb je teleport bez sweepu.

### Rozestupy na trase (headway)

Na uzavřené smyčce by rychlejší auto vždy dojelo pomalejší a už by za ním
zůstalo. Po pár minutách by se tak všechna auta jedné trasy slila do jedné
kolony a zbytek města by zůstal prázdný. Proto `UpdateRouteHeadway` v každém
snímku:

- projde `OtherCars` a u aut na stejné `Route` (data čte přes
  `GetRouteProgress`) spočítá vzdálenost po trase k nejbližšímu autu před sebou:
  `RouteGap = (jeho DistanceAlongRoute - moje + délka) mod délka`. Pokud je
  auto na trase samo, `RouteGap` se rovná délce trasy.
- spočítá `RouteCarCount` (počet aut na trase) a
  `IdealRouteGap = délka trasy / RouteCarCount`,
- nastaví `CruiseSpeed = min(MaxCruiseSpeed, Speed * clamp(1 + HeadwayGain *
  (RouteGap / IdealRouteGap - 1), MinCruiseFactor, MaxCruiseFactor))`.

Auto, které má před sebou velkou mezeru, zrychlí. Auto, které někoho dojíždí,
zpomalí. Auta se tak na trase sama rovnoměrně rozprostřou a kolona, např. po
zastavení za hráčem, se rozpadne. `Speed` dál určuje, jak rychle auto jezdí ve
srovnání s ostatními. V ustáleném stavu jedou všechna auta jedné trasy stejně
rychle a pomalejší auta mají před sebou větší mezeru. `ObstacleGap` dál hlídá
skutečné překážky a má přednost.

Nastavení (kategorie `Traffic Headway`, výchozí hodnoty ověřené v PIE):

- `HeadwayGain` – jak silně auto reaguje na odchylku od ideální mezery (`1.0`)
- `MinCruiseFactor` / `MaxCruiseFactor` – meze násobku `Speed` (`0.6` / `1.5`).
  Poměr max/min musí být větší než poměr rychlostí nejrychlejšího a
  nejpomalejšího auta na trase. Jinak rovnováha neexistuje a kolona se znovu
  vytvoří.
- `MaxCruiseSpeed` – horní mez rychlosti v cm/s (`1300`, hráč má `1400`).
  `BrakeDeceleration` musí být aspoň `MaxCruiseSpeed² / (DetectDistance - StopDistance)`.

Protijedoucí
pruh je od středu `300`, takže do pásu `DetectHalfWidth = 200` nepatří. Trasy
se smí napojovat a sdílet úseky ve stejném směru (trasa centrem a prostřední
okruh). Křížení v pravém úhlu funguje podle toho, kdo přijede dřív, a při
vzájemném čekání rozhodne priorita. Čelně proti sobě ve stejném pruhu
trasy vést nelze.

Proměnné na instanci v mapě (kategorie `Traffic`):

- `Route` – `BP_TrafficRoute`, po kterém auto jezdí
- `Speed` – základní cestovní rychlost v cm/s (hráč má max. `1400`); skutečnou rychlost upravuje headway
- `StartDistance` – kde na trase auto začíná; construction script auto v editoru rovnou posadí na toto místo
- `CurrentSpeed`, `CruiseSpeed`, `ObstacleGap`, `RouteGap`, `IdealRouteGap`, `RouteCarCount`, `OtherCars`, `Priority` – jen za běhu, needitovat

Reakce na překážky (kategorie `Traffic Avoidance`, výchozí hodnoty ověřené v PIE):

- `DetectDistance` – od jaké vzdálenosti středů auto zpomaluje (`1500`)
- `StopDistance` – vzdálenost středů, na které auto stojí (`600`, tj. asi `200` mezi nárazníky)
- `DetectHalfWidth` – poloviční šířka pásu před autem (`200`)
- `Acceleration` – rozjezd v cm/s² (`600`)
- `BrakeDeceleration` – brzdění v cm/s² (`4000`; musí být aspoň `Speed² / (DetectDistance - StopDistance)`, jinak auto přejede `StopDistance`)

Trasy a auta v `L_DeliveryTown` (složka `Gameplay/Traffic`, celkem 19 aut, rozmístěných rovnoměrně po délce trasy):

| Trasa | Body | Směr | Délka | Rychlosti aut (`Speed`) |
|---|---|---|---|---|
| `TrafficRoute_OuterRing` | `±7350` | po směru hodin, vnitřní pruh | ~57 800 | 6 aut: 900, 700, 1100, 800, 1000, 650 |
| `TrafficRoute_OuterRing_CCW` | `±7650` | proti směru hodin, vnější pruh | ~60 200 | 6 aut: 850, 1050, 700, 950, 750, 1200 |
| `TrafficRoute_MiddleRing` | `±3350` | po směru hodin | ~25 800 | 4 auta: 800, 600, 1000, 700 |
| `TrafficRoute_Center` | `(-3350, 650)`, `(1350, 650)`, `(1350, 3350)`, `(-3350, 3350)` | po směru hodin, středem mapy (y = 650); spodní a levý úsek sdílí s prostředním okruhem | ~13 800 | 3 auta: 650, 850, 1000 |

Model vozidla (kategorie `Traffic Model`, nastavuje se v Class Defaults
childu, construction script je promítne do komponent):

- `VehicleMeshAsset` – mesh karoserie
- `MeshOffset` – posun a natočení meshe vůči středu `CarBox`; přední část vozidla musí mířit na `+X`
- `CollisionExtent` – poloviční rozměry `CarBox`
- `HeightOffset` – výška středu `CarBox` nad spline (výchozí `74.5`)

Každý model vozidla je child Blueprint `BP_TrafficCar` (`BP_TrafficCar_<Model>`)
s vlastními výchozími hodnotami. Díly navíc (např. kola) se přidají jako
komponenty pod `VehicleMesh`, aby sledovaly `MeshOffset`. První model je
`BP_TrafficCar_Sports` (karoserie a kola sportovního auta, `Speed = 900`,
`MeshOffset` = `(0, 0, -74.5)`, yaw `-90`, protože mesh SportsCar má předek na `+Y`).
