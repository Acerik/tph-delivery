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

Manager poskytuje funkce:

- `CreateOrder`
- `PickupPackage(PickupPoint)` – přijme pouze aktivní pickup ve stavu `WaitingForPickup`, přepne objednávku na `Delivering` a aktivuje delivery marker
- `CompleteOrder(DeliveryPoint)` – přijme pouze skutečný delivery point aktivní objednávky ve stavu `Delivering`, přičte `BaseReward` právě jednou, zvýší počet doručení, deaktivuje oba body, vynuluje čas a stav objednávky a po dvousekundové prodlevě zavolá `CreateOrder`
- `FailOrder`

Manager vlastní:

- `CurrentOrder` (`S_DeliveryOrder`)
- `DeliveryPoints` (pole instancí `BP_DeliveryPoint` načtených z mapy)
- `CurrentScore`
- `CompletedDeliveries`
- `bHasActiveOrder`

Pro pozdější napojení mapy a HUD jsou rezervované eventy:

- `OrderCreated`
- `PackagePickedUp`
- `OrderCompleted`
- `OrderFailed`
- `ScoreChanged`

## Dočasný jednoduchý HUD

`WBP_DeliveryHUD` zobrazuje, zda je zásilka aktivní, aktuální skóre a počet
dokončených zásilek. `BP_DeliveryGameMode` jej při `BeginPlay` vytvoří a přidá
do viewportu právě jednou. Pro rychlou prototypovou verzi widget hodnoty čte z
`BP_DeliveryManager` v `EventTick`; při implementaci `GAME-08` a `UI-02` se má
toto napojení nahradit event dispatchery.

`S_DeliveryOrder` používá pro `PickupPoint` a `DeliveryPoint` obecnou referenci na `Actor`; za běhu je `CreateOrder` plní instancemi `BP_DeliveryPoint`. Po dokončení se objednávka přepne na `Inactive`, vynuluje čas a odměnu a ponechá reference na právě deaktivované body do okamžiku, kdy je po dvousekundové prodlevě přepíše další `CreateOrder`.
