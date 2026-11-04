# Tiny Delivery – názvy a rozhraní

## Konvence názvů

- `BP_` – gameplay a world Blueprinty
- `WBP_` – UI widgety
- `BPI_` – Blueprint interfaces
- `E_` – enumy
- `S_` – struktury
- `DT_` – data tables
- `L_` – mapy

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

`CurrentScore` začíná při nové hře na `0`. Jediné platné dokončení objednávky
přičte její `BaseReward` (aktuálně `100`) právě jednou a následně vyvolá
`ScoreChanged(NewScore)` s už uloženou výslednou hodnotou.

Pro napojení mapy a HUD manager vyvolává event dispatchery:

- `OrderCreated(Order: S_DeliveryOrder)` – jednou po vytvoření a aktivaci pickup markeru
- `PackagePickedUp(Order: S_DeliveryOrder)` – jednou po platném převzetí a aktivaci delivery markeru
- `OrderCompleted(CompletedDeliveries: int)` – jednou po platném doručení a zvýšení počtu zásilek
- `OrderFailed()` – jednou při platném selhání aktivní objednávky
- `ScoreChanged(NewScore: int)` – po změně skóre, aktuálně jednou při platném doručení
- `TimeChanged(SecondsRemaining: int)` – po vytvoření objednávky a při každém kroku časovače; časovač se spustí až po platném převzetí a ruší se při dokončení i selhání

Po vypršení času se nová objednávka automaticky nevytváří. `bHasActiveOrder`
zůstane `false` a `CurrentOrder.State` zůstane `Failed`, takže pozdní overlap na
původním delivery pointu nemůže objednávku dokončit ani změnit skóre.

Po `OrderFailed` HUD zobrazí a zaměří tlačítko `Btn_Restart` s textem
`NOVÁ HRA`, zapne kurzor a přepne vstup do UI režimu. Tlačítko znovu otevře
`L_DeliveryTown`; nový level proto vytvoří čistou instanci manageru, vozidla i
HUDu a obnoví výchozí skóre `0`, počet zásilek `0` a novou objednávku s časem
`60`. Před otevřením levelu a znovu při `EventConstruct` HUD skryje kurzor,
vyprázdní starý vstup a nastaví `Game Only`, aby nové vozidlo po restartu znovu
přijímalo ovládání. Při `OrderCreated` je tlačítko opět skryté.

## Dočasný jednoduchý HUD

`WBP_DeliveryHUD` má na tmavém poloprůhledném panelu vyhrazené řádky pro
stav/cíl, čas, skóre a počet dokončených zásilek. `BP_DeliveryGameMode` jej při
`BeginPlay` vytvoří a přidá do viewportu právě jednou. Widget při
`EventConstruct` jednou najde `BP_DeliveryManager`, načte výchozí hodnoty a
naváže handlery na `OrderCreated`, `PackagePickedUp`, `OrderCompleted`,
`OrderFailed`, `ScoreChanged` a `TimeChanged`; průběžný `EventTick` už nepoužívá. Stavový text
ukazuje instrukci k vyzvednutí nebo doručení a krátkou zprávu po dokončení či
selhání. `Txt_Time` zobrazuje `SecondsRemaining` jako celé sekundy a při
`EventConstruct` se nejdřív inicializuje z `CurrentOrder.TimeRemaining`, takže
HUD čas sám nepočítá.

`S_DeliveryOrder` používá pro `PickupPoint` a `DeliveryPoint` obecnou referenci na `Actor`; za běhu je `CreateOrder` plní instancemi `BP_DeliveryPoint`. Po dokončení se objednávka přepne na `Inactive`, vynuluje čas a odměnu a ponechá reference na právě deaktivované body do okamžiku, kdy je po dvousekundové prodlevě přepíše další `CreateOrder`.
