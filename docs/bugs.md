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
