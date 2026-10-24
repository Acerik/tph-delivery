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
- `CompleteOrder(DeliveryPoint)` – přijme pouze skutečný delivery point aktivní objednávky ve stavu `Delivering`, přičte `BaseReward` právě jednou, zvýší počet doručení, nastaví stav `Completed` a deaktivuje oba body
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

`S_DeliveryOrder` používá pro `PickupPoint` a `DeliveryPoint` obecnou referenci na `Actor`; za běhu je `CreateOrder` plní instancemi `BP_DeliveryPoint`. Neaktivní objednávka má prázdné reference, nulový čas a odměnu a stav `Inactive`; platné hodnoty nastaví `CreateOrder` při vytvoření skutečné objednávky.
