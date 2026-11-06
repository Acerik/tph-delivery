# Známé chyby

## Auto se po nárazu nemůže rozjet ani vycouvat

**Stav:** otevřeno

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

**Stav:** otevřeno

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
