# Tiny Delivery – plán vývoje

Tento dokument je společný checklist pro vývoj hry ve dvou lidech. Hlavní úkol se odškrtne až po splnění jeho podbodů a ověření v Play In Editor.

## Rozdělení odpovědností

- **Člověk A – Gameplay:** objednávky, čas, skóre, kolize, ukládání a vozidlo.
- **Člověk B – World/UI:** mapa, doručovací místa, HUD, provoz, grafika a zvuky.
- Každý binární Unreal asset má v jednu chvíli jen jednoho vlastníka.
- Hlavní mapu upravuje Člověk B, BP_SportsCarPawn upravuje Člověk A.
- Herní pravidla nepatří do Level Blueprintu.

## Stav před zahájením

- [x] Založit Unreal Engine 5 projekt.
- [x] Přidat testovací mapu.
- [x] Importovat model vozidla.
- [x] Vytvořit BP_SportsCarPawn.
- [x] Implementovat základní ovládání vozidla.

## Etapa 0 – příprava projektu

### Společné

- [X] **[SETUP-01] Ověřit současný stav vozidla** *(základní jízda a pohyb fungují)*
  - Vyzkoušet rozjezd, zatáčení, couvání, kameru a fyzikální kolize.
  - Zkontrolovat, zda se auto při běžné jízdě nezasekává nebo nepropadá mapou.
  - Navrhnout vrácení převráceného auta, například klávesou R.
  - **Hotovo, když:** lze několik minut jezdit bez runtime chyb.

- [x] **[SETUP-02] Připravit strukturu Content složek**
  - Vytvořit složky Blueprints/Core, Delivery a Traffic.
  - Vytvořit složky UI, Data a Levels.
  - Existující assety přesouvat v Unreal Editoru a následně použít Fix Up Redirectors; v této etapě nebylo nutné žádné existující assety přesunout.
  - **Hotovo, když:** nové assety mají jasně určené místo a reference nejsou rozbité.

- [x] **[SETUP-03] Založit hlavní mapu L_DeliveryTown** *(vytvořeno a ověřeno přes Unreal MCP)*
  - Přidat Player Start, základní osvětlení a provizorní podlahu.
  - Původní test-map ponechat pro izolované testování vozidla.
  - **Hotovo, když:** novou mapu lze otevřít a samostatně spustit.

- [X] **[SETUP-04] Nastavit výchozí mapu a GameMode** *(konfigurace a PIE test hotové přes Unreal MCP, zbývá kontrola po restartu editoru)*
  - Nastavit L_DeliveryTown jako Editor Startup Map a Game Default Map.
  - Po vytvoření BP_DeliveryGameMode jej nastavit jako výchozí GameMode.
  - Nastavení ověřit po novém otevření projektu.
  - **Hotovo, když:** Play i build vždy spustí správnou mapu a vozidlo.

- [x] **[SETUP-05] Nastavit Git LFS** *(uasset a umap jsou v LFS; automatické zamykání je vypnuté)*
  - Přidat LFS pravidla pro soubory uasset a umap.
  - Automatické LFS zamykání je vypnuté, aby Unreal mohl assety ukládat bez read-only blokace.
  - Domluvit pravidlo, že jeden asset neupravují oba lidé současně.
  - **Hotovo, když:** nové Unreal assety Git eviduje přes LFS.

- [x] **[SETUP-06] Dohodnout názvy a rozhraní** *(konvence a rozhraní jsou v docs/interfaces.md)*
  - Používat prefixy BP_, WBP_, BPI_, E_, S_, DT_ a L_.
  - Dohodnout názvy eventů mezi Delivery Managerem, mapou a HUD.
  - Určit, která data poskytuje gameplay a která UI pouze zobrazuje.
  - **Hotovo, když:** oba lidé mohou pracovat bez průběžného přejmenovávání assetů.

- [X] **[SETUP-07] Ověřit čisté spuštění projektu**
  - Otevřít projekt na druhém počítači nebo z čistého klonu.
  - Ověřit, že není závislý na lokálních generovaných souborech.
  - **Hotovo, když:** oba vývojáři spustí stejnou funkční verzi.

### Datový model objednávky

- [x] **[DATA-01] Vytvořit enum E_DeliveryState** *(vytvořeno a ověřeno přes Unreal MCP)*
  - Přidat stavy Inactive, WaitingForPickup, Delivering, Completed a Failed.
  - **Hotovo, když:** Delivery Manager umí jednoznačně určit fázi objednávky.

- [x] **[DATA-02] Vytvořit struct S_DeliveryOrder** *(vytvořeno a ověřeno přes Unreal MCP)*
  - Uložit pickup point, delivery point, TimeLimit, TimeRemaining, BaseReward a stav.
  - Nastavit bezpečné výchozí hodnoty.
  - **Hotovo, když:** jedna proměnná obsahuje celý popis aktivní objednávky.

## Etapa 1 – první kompletní zásilka

### Člověk A – Gameplay

- [x] **[GAME-01] Vytvořit BP_DeliveryGameMode** *(výchozí Pawn a inicializace manageru ověřeny v PIE)*
  - Nastavit BP_SportsCarPawn jako výchozí Pawn.
  - Při startu inicializovat Delivery Manager.
  - Detailní gameplay logiku ponechat v manageru, ne v GameMode.
  - **Hotovo, když:** nová hra automaticky vytvoří potřebné gameplay objekty.

- [x] **[GAME-02] Vytvořit BP_DeliveryManager** *(stav, funkce a omezení jedné aktivní objednávky ověřeny v PIE)*
  - Spravovat aktuální objednávku, čas, skóre a počet doručení.
  - Připravit funkce CreateOrder, PickupPackage, CompleteOrder a FailOrder.
  - Zajistit, aby existovala nejvýše jedna aktivní objednávka.
  - **Hotovo, když:** herní smyčka nepotřebuje logiku v Level Blueprintu.

- [x] **[GAME-03] Načíst doručovací místa z mapy** *(načtení pole, kontrola minima a diagnostika ověřeny v PIE přes Unreal MCP)*
  - Při startu získat všechny instance BP_DeliveryPoint.
  - Uložit je do pole a ověřit, že existují alespoň dvě.
  - Při nedostatku bodů zobrazit srozumitelnou diagnostickou chybu.
  - **Hotovo, když:** manager zná všechny body umístěné v mapě.

- [x] **[GAME-04] Generovat náhodnou objednávku** *(odlišné body, výchozí hodnoty a jediný aktivní pickup marker ověřeny opakovaně v PIE)*
  - Náhodně vybrat pickup a odlišný delivery point.
  - Nastavit počáteční stav, čas a základní odměnu.
  - Aktivovat pouze pickup marker.
  - **Hotovo, když:** opakované generování nikdy nevybere stejné místo dvakrát.

- [x] **[GAME-05] Implementovat převzetí zásilky** *(vehicle trigger, validace bodu a stavu i přepnutí markerů ověřeny v PIE přes Unreal MCP)*
  - Reagovat na vstup hráčova vozidla do aktivního pickup triggeru.
  - Ověřit správný bod a stav WaitingForPickup.
  - Přepnout stav na Delivering, skrýt pickup a aktivovat cíl.
  - **Hotovo, když:** pickup nelze spustit dvakrát ani na neaktivním místě.

- [x] **[GAME-06] Implementovat dokončení zásilky** *(správný cíl, stav Delivering, jednorázová odměna i deaktivace markerů ověřeny v PIE přes Unreal MCP)*
  - Přijmout událost pouze ze správného delivery pointu.
  - Ověřit stav Delivering.
  - Přičíst odměnu, zvýšit počet zásilek a deaktivovat oba body.
  - **Hotovo, když:** jedno platné doručení změní skóre právě jednou.

- [x] **[GAME-07] Automaticky vytvořit další objednávku** *(dvousekundová prodleva, blokace triggerů, reset objednávky a dva navazující cykly ověřeny v PIE přes Unreal MCP)*
  - Po krátké prodlevě zavolat CreateOrder.
  - Během prodlevy zablokovat staré triggery.
  - Vynulovat stav a čas předchozí objednávky.
  - **Hotovo, když:** lze bez restartu splnit několik zásilek za sebou.

- [x] **[GAME-08] Připravit event dispatchery** *(vytvořeny, napojeny na jediné úspěšné větve a ověřeny v PIE přes Unreal MCP)*
  - Vytvořit OrderCreated, PackagePickedUp, OrderCompleted, OrderFailed a ScoreChanged.
  - Eventům předat pouze data potřebná pro HUD a mapu.
  - Každý event vyvolat na jediném jasně definovaném místě.
  - **Hotovo, když:** UI nemusí stav hry každý frame samo hledat nebo počítat.

- [x] **[GAME-09] Přidat základní skóre** *(CurrentScore začíná na 0, platné doručení přidá BaseReward 100 právě jednou a vyvolá ScoreChanged; ověřeno v PIE přes Unreal MCP)*
  - Vytvořit CurrentScore a za doručení přidat například 100 bodů.
  - Po každé změně vyvolat ScoreChanged.
  - **Hotovo, když:** každé doručení zvýší skóre o přesně definovanou hodnotu.

- [x] **[GAME-10] Přidat časový limit** *(TimeRemaining se nastaví podle délky trasy, odpočet přes sekundový gameplay timer se spustí až po pickup a na nule se zastaví; ověřeno v PIE přes Unreal MCP)*
  - Při vytvoření objednávky nastavit TimeRemaining.
  - Odpočet spustit až při převzetí zásilky.
  - Zastavit jej po dokončení nebo selhání.
  - Pro gameplay použít timer, ne Tick ve widgetu.
  - **Hotovo, když:** čas běží jen během doručování a neklesne pod nulu.

### Člověk B – World/UI

- [X] **[MAP-01] Vytvořit blockout města**
  - Navrhnout malou uzavřenou silniční síť.
  - Přidat křižovatky, kratší i delší cesty a místa pro otočení.
  - Neřešit finální grafiku; prioritou je měřítko a průjezdnost.
  - **Hotovo, když:** všechny části mapy jsou propojené a sjízdné.

- [X] **[MAP-02] Vytvořit BP_DeliveryPoint**
  - Přidat trigger, viditelný marker a identifikaci místa.
  - Vytvořit funkce pro režim pickup, delivery a inactive.
  - Trigger nechat reagovat pouze na hráčovo vozidlo.
  - Blueprint nesmí sám měnit skóre nebo generovat objednávku.
  - **Hotovo, když:** jeden Blueprint lze použít pro oba typy cíle.

- [X] **[MAP-03] Rozmístit první doručovací místa**
  - Umístit alespoň 4–8 instancí BP_DeliveryPoint.
  - Vyhnout se úzkým místům, obrubníkům a středu provozu.
  - Každý bod vyzkoušet příjezdem a odjezdem autem.
  - **Hotovo, když:** všechny body lze spolehlivě aktivovat vozidlem.

- [X] **[MAP-04] Odlišit pickup a delivery**
  - Použít rozdílnou barvu, ikonu nebo světelný efekt.
  - Neaktivní body skrýt nebo výrazně potlačit.
  - Ověřit čitelnost z kamery za vozidlem.
  - **Hotovo, když:** hráč okamžitě pozná, kam má jet.

- [x] **[UI-01] Vytvořit WBP_DeliveryHUD** *(stav/cíl, čas, skóre a počet zásilek jsou na čitelném tmavém panelu; jediné přidání do viewportu a rozložení ověřeny v PIE přes Unreal MCP)*
  - Vyhradit místo pro cíl, čas, skóre a počet zásilek.
  - Zajistit čitelnost proti světlému i tmavému pozadí.
  - Widget přidat do viewportu pouze jednou.
  - **Hotovo, když:** HUD je vidět po celou hru a nepřekáží při řízení.

- [x] **[UI-02] Napojit HUD na stav objednávky** *(EventTick odstraněn; HUD reaguje na OrderCreated, PackagePickedUp, OrderCompleted, OrderFailed a ScoreChanged; pickup i doručení ověřeny v PIE přes Unreal MCP)*
  - Po OrderCreated zobrazit instrukci k vyzvednutí.
  - Po PackagePickedUp změnit instrukci na doručení.
  - Po dokončení nebo selhání zobrazit krátkou zprávu.
  - **Hotovo, když:** text vždy odpovídá stavu Delivery Manageru.

- [x] **[UI-03] Zobrazit čas** *(před vyzvednutím HUD ukazuje `Čas: --`, po vyzvednutí zobrazí celé sekundy z objednávky a dále reaguje na TimeChanged; skrytí, odhalení, průběžný odpočet i opětovné skrytí u další objednávky ověřeny v PIE přes Unreal MCP)*
  - Čas formátovat jako celé sekundy nebo MM:SS.
  - Hodnotu pouze číst z gameplay systému; UI ji samo nepočítá.
  - **Hotovo, když:** HUD a Delivery Manager ukazují stejnou hodnotu.

- [X] **[UI-04] Zobrazit skóre a počet zásilek**
  - Aktualizovat skóre přes ScoreChanged.
  - Po doručení zvýšit zobrazený počet zásilek.
  - Při nové hře nastavit správné výchozí hodnoty.
  - **Hotovo, když:** restart nezobrazí data z minulé hry.

- [x] **[UI-05] Přidat navigaci k cíli** *(šipka a vzdálenost v HUDu sledují aktivní pickup/delivery bod; růžová odpovídá pickup markeru, modrá delivery markeru; přepnutí, skrytí šipky do 20 m a skrytí při neaktivní objednávce ověřeno v PIE přes Unreal MCP)*
  - Přidat world-space marker nebo šipku ukazující směr.
  - Navázat ji na právě aktivní pickup nebo delivery point.
  - Skrýt ji, pokud není objednávka aktivní.
  - **Hotovo, když:** hráč najde cíl i bez znalosti mapy.

### Integrační bod 1 – vertical slice

- [X] Hra po spuštění vytvoří právě jednu objednávku.
- [X] Zásilku lze převzít pouze na aktivním pickup místě.
- [X] Po převzetí se aktivuje správný delivery cíl.
- [X] Doručení přidá body právě jednou.
- [X] Po doručení vznikne nová platná objednávka.
- [X] HUD odpovídá stavu, času a skóre manageru.
- [X] Celý průchod proběhne bez Blueprint runtime errorů.

## Etapa 2 – dokončení MVP

### Člověk A – Gameplay

- [x] **[SCORE-01] Přidat bonus za rychlé doručení** *(odměna je BaseReward + round(TimeRemaining × BonusPerRemainingSecond); oba balanční parametry jsou editovatelné a dvě rozdílné odměny i blokace opakovaného přičtení byly ověřeny v PIE přes Unreal MCP)*
  - Použít jednoduchý vzorec, například 100 + zbývající sekundy krát 2.
  - Bonus vypočítat pouze jednou při dokončení.
  - Koeficienty ponechat editovatelné pro balancování.
  - **Hotovo, když:** rychlejší doručení stejné trasy přinese více bodů.

- [x] **[SCORE-02] Přidat penalizaci za kolize** *(objekty s BPC_ScorePenaltyObstacle jsou rozpoznány ve vozidle přes EventHit; marker je osazen na 63 aktuálních budovách, plotech a stromech v L_DeliveryTown; manager ignoruje rychlost pod editovatelným limitem, odečte editovatelnou pevnou penalizaci, ořízne skóre na nulu a vyvolá ScoreChanged; slabý a silný náraz i dolní limit ověřeny v PIE přes Unreal MCP)*
  - Zachytit kolizi auta s relevantní překážkou nebo provozem.
  - Podle síly impulzu nebo rychlosti ignorovat lehké dotyky.
  - Odečíst pevnou nebo odstupňovanou hodnotu a informovat HUD.
  - **Hotovo, když:** neopatrná jízda měřitelně sníží skóre.

- [x] **[SCORE-03] Ošetřit opakovanou penalizaci** *(BP_DeliveryManager používá editovatelný CollisionPenaltyCooldown 0,75 s a herní čas poslední skutečně odečtené penalizace; další hit během cooldownu ignoruje, skóre zůstává oříznuté na nulu; kompilace bez varování a runtime hodnoty ověřeny v PIE přes Unreal MCP)*
  - Po nárazu spustit cooldown přibližně 0,75 sekundy.
  - Během cooldownu ignorovat hit eventy stejné nehody.
  - Skóre nenechat klesnout pod nulu.
  - **Hotovo, když:** opření auta o objekt neodečítá body každý frame.

- [x] **[TIME-01] Zpracovat vypršení času** *(při nule se objednávka přepne na Failed, timer a oba markery se deaktivují, OrderFailed aktualizuje HUD a opožděný overlap nepřidá skóre ani doručení; ověřeno v PIE přes Unreal MCP)*
  - Při nule nastavit stav Failed.
  - Deaktivovat delivery pointy a zastavit timer.
  - Zablokovat opožděné dokončení a vyvolat OrderFailed.
  - **Hotovo, když:** po vypršení času nelze zásilku dokončit.

- [x] **[GAME-11] Přidat konec a restart hry** *(po selhání zůstane smyčka zastavená a HUD zpřístupní tlačítko NOVÁ HRA; restart znovu načte L_DeliveryTown, vynuluje stav, čas, skóre i počet zásilek a dva následné restarty vytvořily vždy právě jeden manager, pawn a HUD; ověřeno v PIE přes Unreal MCP)*
  - Po selhání zastavit běžnou gameplay smyčku.
  - Umožnit restart přes UI.
  - Vynulovat skóre, počet zásilek, čas a stav objednávky.
  - **Hotovo, když:** několik restartů nevytvoří duplicitní objekty, timery ani widgety.

- [x] **[GAME-12] Nastavit čas podle délky trasy** *(čas se počítá z Manhattan vzdálenosti v osách X/Y, násobí editovatelnou rezervou na objížďku a omezuje minimem/maximem; krátká, střední i delší trasa, odpočet a HUD ověřeny v PIE přes Unreal MCP)*
  - Změřit vzdálenost pickup–delivery nebo použít kategorie tras.
  - Přidat minimální čas a rezervu pro zatáčení a provoz.
  - Parametry ponechat editovatelné.
  - **Hotovo, když:** krátké trasy nejsou triviální a dlouhé nejsou nesplnitelné.

- [x] **[SAVE-01] Ukládat nejlepší skóre** *(BP_DeliverySaveGame s HighScore ve slotu `DeliverySave`; BP_DeliveryGameInstance při Event Init načte existující slot nebo vytvoří nový, RegisterScore uloží jen překonaný rekord; vytvoření slotu, zápis rekordu 150, jeho načtení v novém PIE (`Rekord: 150`) i nepřepsání horším skóre 50 ověřeny přes Unreal MCP)*
  - Vytvořit SaveGame Blueprint s hodnotou HighScore.
  - Při startu načíst existující slot nebo vytvořit nový.
  - Na konci uložit pouze překonaný rekord.
  - **Hotovo, když:** rekord zůstane uložený po restartu editoru nebo buildu.

### Člověk B – World/UI

- [X] **[MAP-05] Nahradit blockout low-poly prostředím**
  - Postupně přidat domy, silnice, parky a dekorace.
  - Zachovat otestované rozměry silnic a průjezdnost.
  - Dekorace neumisťovat do gameplay Blueprintů.
  - **Hotovo, když:** mapa působí jako město a herní smyčka stále funguje.

- [x] **[MAP-06] Doplnit alternativní trasy** *(mapa rozšířena na 16×16 dlaždic: vnější okruh, prostřední okruh s kruhovým objezdem na jihu a 15 propojek mezi okruhy, takže mezi body vede více cest; čtvrti jsou barevně odlišené (jih obytná, sever centrum, západ parky + nemocnice, východ obchody); síť nemá slepé konce a okraj drží neviditelné hraniční zdi; souvislost ověřena snímkem shora, průjezd celého západního okruhu a zastavení o zeď ověřeny v PIE přes bDebugDrive)*
  - Vytvořit kratší riskantní a delší bezpečnější cesty.
  - Přidat orientační body nebo barevně odlišné části města.
  - Odstranit slepá místa, ze kterých se auto obtížně vrací.
  - **Hotovo, když:** hráč se může rozhodovat mezi více cestami.

- [x] **[MAP-07] Rozšířit doručovací místa** *(na mapě je 13 bodů rozložených po celé mapě (centrum, prostřední okruh, vnější okruh na všech čtyřech stranách) a manager v PIE načte všech 13; trace shora ověřil, že trigger každého bodu leží na asfaltu nebo na něj zasahuje (bod 6 u budovy je dosažitelný ze západu); ve třech PIE během se auto přes bDebugDrive rozjelo 1000 jednotek (u bodu 6 700) před bodem v pravém pruhu a vjelo do něj; všech 13 bodů reagovalo: pickup 0, 1, 2, 4, 6, 7, 9, 10, delivery 2, 3, 5, 6, 7, 8, 10, 11, 12 (u bodu 11 doložené tím, že hned vznikla další aktivní objednávka); 13 objednávek mělo 13 různých dvojic a pickup se nikdy nerovnal deliveru)*
  - Připravit přibližně 10–15 bodů s různými vzdálenostmi.
  - Rozložit je po celé mapě.
  - Každý bod samostatně projet a ověřit.
  - **Hotovo, když:** objednávky využívají celou mapu a rychle se neopakují.

- [X] **[MAP-08] Přidat překážky**
  - Použít značky, popelnice, ploty nebo zaparkovaná auta.
  - Nastavit jednoduché a spolehlivé kolize.
  - Neblokovat delivery triggery ani povinné průjezdy.
  - **Hotovo, když:** překážky podporují opatrnou jízdu a nejsou nespravedlivé.

- [x] **[UI-06] Zvýraznit docházející čas** *(nahoře uprostřed HUDu je progress bar napojený na TimeChanged; podle podílu zbývajícího času je zelený nad 60 %, oranžový mezi 20–60 % a červený pod 20 %; před vyzvednutím a po dokončení či selhání je skrytý; všechny barevné stavy i skrytí ověřeny v PIE přes Unreal MCP)*
  - Při nízkém čase změnit barvu nebo přidat pulzování.
  - Volitelný zvuk přehrát jen jednou.
  - Efekt odstranit po dokončení, selhání a restartu.
  - **Hotovo, když:** hráč si hrozícího konce všimne bez soustředění na číslo.

- [x] **[UI-07] Přidat odezvu změny skóre** *(HUD porovnává nové a předchozí skóre, zeleně zobrazí přičtené body a červeně odečtené; jediný obnovovaný timer skryje zprávu po 1,25 s; oba směry i čistý start ověřeny v PIE přes Unreal MCP)*
  - Krátce zobrazit přičtené body po doručení.
  - Odlišně zobrazit odečtené body po nárazu.
  - Zabránit překrývání několika animací.
  - **Hotovo, když:** hráč vždy pozná důvod změny skóre.

- [x] **[UI-08] Vytvořit obrazovku konce hry** *(centrální panel, konečné skóre, počet zásilek, session rekord a funkční restart jsou implementované a ověřené v PIE; rekord přežije `NOVÁ HRA`/`OpenLevel`, trvalé uložení po vypnutí hry zůstává v SAVE-01)*
  - Zobrazit konečné skóre, počet zásilek a rekord.
  - Přidat tlačítko pro novou hru a případně ukončení.
  - Správně přepnout kurzor a ovládání UI.
  - **Hotovo, když:** po selhání lze hru bez problémů restartovat.

- [x] **[AI-01] Vytvořit vozidlo provozu** *(`BP_TrafficCar` jede po spline z `BP_TrafficRoute` konstantní rychlostí `Speed` a na konci smyčky plynule pokračuje od začátku; model vozidla (mesh, posun, kolize) je v proměnných `Traffic Model`, takže každý model je child Blueprint s vlastní rychlostí, první je `BP_TrafficCar_Sports`; trasa `TrafficRoute_OuterRing` vede pravým pruhem vnějšího okruhu se zaoblenými rohy; v PIE auto prošlo smyčkou dvakrát (rychlost dočasně 4000), všechny vzorky polohy ležely na trase; střed pruhu je 150 od osy silnice (body ±7350), trace v 2730 bodech kolem trasy (±95 do stran) ověřil, že auto zůstává na asfaltu; karoserie natočená yaw -90, aby délka auta ležela ve směru jízdy)*
  - Připravit jednoduchý traffic actor oddělený od hráčova auta.
  - Vést jej po spline nebo seznamu bodů konstantní rychlostí.
  - Na konci trasy bezpečně pokračovat ve smyčce.
  - **Hotovo, když:** jedno AI auto opakovaně projede trasu bez opuštění silnice.

- [x] **[AI-02] Přidat více tras a reakci na překážky** *(čtyři trasy (vnější okruh v obou směrech, prostřední okruh a trasa středem mapy, která se na prostřední okruh napojuje; vzájemné čekání rozhoduje náhodná `Priority`), ověřené trace podél trasy na asfaltu, celkem 19 aut s rychlostmi 600–1200 (rychlejší dojíždějí pomalejší a jedou v koloně; po ~45 s v PIE žádné auto nestálo, nejmenší rozestup na trase 1158; s trasou centrem v PIE 3 měření ~40 s, napojení i odpojení bez zastavení a překryvu); `BP_TrafficCar` hlídá pás před sebou (ostatní auta provozu a hráč), od `DetectDistance` zpomaluje, na `StopDistance` stojí a po uvolnění se rozjede; v PIE: zastavené auto → auto za ním zastavilo 600 za ním a po obnovení rychlosti jelo v koloně, auto zastavilo 600 před hráčem a po uvolnění pokračovalo, protisměr ani hráč vedle pruhu falešné brzdění nevyvolaly; oprava: auta se časem slévala do trvalých kolon, `UpdateRouteHeadway` teď drží rovnoměrné rozestupy na trase (rychlost podle mezery k dalšímu autu oproti ideálu), v PIE se úplná kolona 6 aut po uvolnění do ~2 min rozprostřela na mezery 7 200–12 300 při ideálu 9 628, viz `docs/bugs.md`)*
  - Přidat několik tras s omezeným počtem vozidel.
  - Před auto přidat detekci překážky.
  - Při překážce zpomalit nebo zastavit a poté pokračovat.
  - **Hotovo, když:** provoz mapu oživuje, ale nevytváří trvalé zácpy.

- [x] **[AUDIO-01] Přidat základní zvuky**
  - Zapojeno: převzetí, doručení, penalizace, selhání, nitro a smyčka motoru s výškou tónu podle rychlosti auta.
  - Přidat zvuk převzetí, doručení, penalizace a selhání.
  - Nastavit hlasitost vůči motoru auta.
  - Zabránit vícenásobnému přehrání jednoho eventu.
  - **Hotovo, když:** důležité změny stavu mají jasnou zvukovou odezvu.

### Integrační bod 2 – kompletní MVP

- [X] HUD a gameplay používají stejný čas.
- [X] Rychlejší doručení stejné trasy přinese více bodů.
- [X] Slabá kolize neodečte body a silná ano.
- [X] Jedna nehoda nespustí opakovanou penalizaci.
- [X] Vypršení času ukončí hru a zobrazí výsledek.
- [X] Restart vytvoří čistou novou hru.
- [X] Rekord zůstane zachovaný po novém spuštění.
- [X] Všechna doručovací místa jsou dosažitelná.
- [X] Provoz neblokuje kritická místa.

## Etapa 3 – dokončení a odevzdání

### Člověk A – Gameplay a build

- [X] **[POLISH-01] Ošetřit chybové stavy**
  - Zabránit stejnému pickup a delivery bodu a více objednávkám současně.
  - Ošetřit smazaný nebo neplatný delivery point.
  - Odstranit nebo skrýt dočasné diagnostické výpisy.
  - **Hotovo, když:** opakované hraní nevytvoří neplatný stav ani runtime error.

- [ ] **[POLISH-02] Vyvážit skóre a čas**
  - Zapsat výsledky několika jízd na krátké a dlouhé trase.
  - Upravit odměnu, bonus, čas a kolizní penalizaci.
  - Ověřit rovnováhu mezi rychlostí a opatrností.
  - **Hotovo, když:** riskantní jízda není vždy nejlepší strategie.

- [X] **[BUILD-01] Vytvořit samostatný build**
  - Nastavit platformu, název projektu a mapy pro packaging.
  - Spustit Development build mimo Unreal Editor.
  - Ověřit vstupy, ukládání a načtení správné mapy.
  - **Hotovo, když:** hra funguje na cílovém počítači bez editoru.

- [ ] **[BUILD-02] Připravit finální build**
  - Opravit chyby nalezené v packaged verzi.
  - Odstranit debug zprávy a vývojové ovládání.
  - Vytvořit srozumitelně pojmenovaný archiv.
  - **Hotovo, když:** archiv lze rozbalit a hru přímo spustit.

### Člověk B – prezentace a optimalizace

- [ ] **[POLISH-03] Opravit problémy mapy**
  - Projet všechny silnice a delivery pointy.
  - Opravit neviditelné kolize, mezery, obrubníky a místa zaseknutí.
  - Zkontrolovat bezpečný Player Start.
  - **Hotovo, když:** běžnou jízdou nelze snadno opustit nebo rozbít mapu.

- [ ] **[POLISH-04] Dokončit navigaci a UI**
  - Zkontrolovat markery ze všech částí mapy.
  - Přidat hlavní menu a stručné instrukce ovládání.
  - Sjednotit barvy, fonty a velikosti HUD.
  - **Hotovo, když:** nový hráč zvládne hru bez ústního vysvětlování.

- [X] **[POLISH-05] Zkontrolovat výkon**
  - Sledovat FPS v nejnáročnější části mapy.
  - Omezit traffic a zbytečně složité kolize.
  - U opakovaných dekorací podle potřeby použít instancing.
  - **Hotovo, když:** hra na cílovém počítači běží bez výrazných propadů.

- [ ] **[PRESENT-01] Připravit prezentaci**
  - Zachytit screenshot mapy, HUD, pickup fáze a doručení.
  - Natočit krátký průchod celou herní smyčkou.
  - Připravit přehled rozdělení práce obou členů.
  - **Hotovo, když:** lze během několika minut ukázat koncept i funkční výsledek.

### Finální společné testy

- [ ] Odehrát alespoň jednu desetiminutovou hru bez runtime chyby.
- [ ] Ověřit, že pickup a delivery nikdy nejsou stejné místo.
- [ ] Otestovat slabou, silnou a opakovanou kolizi.
- [ ] Ověřit konec hry při vypršení času.
- [ ] Ověřit několik restartů za sebou.
- [ ] Ověřit rekord po restartu aplikace.
- [ ] Projet všechny delivery pointy a trasy provozu.
- [ ] Ověřit všechno ovládání v samostatném buildu.
- [ ] Ověřit správnou výchozí mapu a GameMode.
- [ ] Zapsat známé chyby, které se nestihnou opravit.
- [ ] Finální build ověřit na jiném počítači.

## Volitelná rozšíření

Začít je řešit až po dokončení a otestování celého MVP.

- [ ] **Různé typy zásilek**
  - Expresní zásilka má kratší čas a vyšší odměnu.
  - Křehká zásilka má větší penalizaci za kolize.
  - Těžká zásilka může ovlivnit ovládání vozidla.

- [ ] **Více současných objednávek**
  - Přidat seznam objednávek do HUD.
  - Oddělit timer a cíle jednotlivých zásilek.

- [x] **Rostoucí obtížnost** *(volba režimu v hlavním menu; ve zkracovacím režimu se po každém doručení odečte 6 s od času vypočteného z trasy, aktuální minimum je 15 s; volný režim zachovává výpočet bez odečtu a aktuální minimum 30 s; funkce obou režimů byla ověřena v PIE)*
  - Nabídnout v menu volný režim a režim se zkracujícím se časem.
  - Ve zkracovacím režimu odečítat nastavitelný počet sekund za každou dokončenou zásilku.
  - Použít nízké samostatné minimum času, aby se hra postupně stala velmi obtížnou.

- [ ] **Peníze a vylepšení vozidla**
  - Oddělit peníze od výsledného skóre.
  - Přidat upgrady rychlosti, akcelerace nebo ovladatelnosti.
  - Nákupy ukládat pomocí SaveGame.

- [ ] **Ukládání progressu**
  - Ukládání nejvyšší výsledku
  - možnost odebrat uložená data v menu (smazat všechno uložené)

- [x] **Výběr vozidla** *(menu podle volby zobrazí sportovní auto, autobus nebo prodejní vozík ve 3D scéně a přepne popis rychlosti a rozjezdu; volba obou nových vozidel, přechod do L_DeliveryTown, správný pawn a pohyb byly ověřeny v PIE přes Unreal MCP)*
  - Přidat výběr vozidla do menu? nebo vlastní položka / level kde bude vidět výběr vozidla
  - Vozidla budou mít jinou maximální rychlost.
  - Bus
  - VendorCart
  

- [x] **[GAME-13] Přidat nitro** *(BP_SportsCarPawn nabíjí NitroAmount při dopředné rychlosti nad 900 a levý Shift ho při plynu vypaluje; rychlost, akcelerace, FOV a délka ramene kamery se plynule prolínají přes NitroBlend; po vyčerpání je nutné Shift pustit a stisknout znovu; WBP_DeliveryHUD ukazuje svislý bar N2O vlevo přes dispatcher NitroChanged; nabíjení 0,30 → 0,54, boost 1400 → 2185 s FOV 104 za 0,9 s a plynulý návrat 1658 → 1400 ověřeny v PIE přes Unreal MCP)*
  - Přidat vstupní akci `Nitro` na levý Shift.
  - Nabíjet nitro při rychlé jízdě a vybíjet ho při podržení Shiftu.
  - Plynule zvýšit rychlost a akceleraci a rozšířit zorné pole kamery.
  - Zobrazit stav nitra v HUD bez Ticku.
  - **Hotovo, když:** nitro se nabíjí jízdou, Shift zrychlí auto až do vyčerpání a bar v HUD odpovídá stavu.

- [x] **Více vozidel** *(BP_BusPawn a BP_VendorCartPawn dědí společné řízení, nitro, zvuk, pauzu a gameplay integraci z BP_SportsCarPawn; mají vlastní model, kameru, maximální rychlost a zrychlení; obě varianty byly zkompilovány a ověřeny v PIE)*
  - Připravit společný rodičovský Vehicle Blueprint.
  - Přidat výběr vozidla a rozdílné vlastnosti.

- [ ] **Rozšíření prostředí**
  - Přidat další část města, počasí nebo denní dobu.
  - Ověřit dopad na výkon a čitelnost trasy.

## Pravidla pracovního postupu

- [ ] Pro každou větší oblast použít samostatnou Git větev.
- [ ] Dělat malé commity s ID úkolu, například GAME-04 Generate delivery order.
- [ ] Integrovat změny alespoň jednou denně.
- [ ] Před úpravou sdíleného uasset nebo umap souboru se domluvit.
- [ ] Nepoužívat názvy jako NewBlueprint, Test2 nebo FinalFinal.
- [ ] Úkol odškrtnout až po splnění podbodů a testu v Play In Editor.
- [ ] Integrační bod odškrtnout až po společném otestování.
