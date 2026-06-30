# SPEC

## §G GOAL
Thermometers puzzle game: fill channel cells on grid to match row/col clues; Unity 6 + StaticEcs + VContainer + R3.

## §C CONSTRAINTS
- Unity 6.0.3; StaticEcs (static generic ECS, no MonoBehaviour systems)
- VContainer DI; LifetimeScope per scene (Bootstrap→Loading→Meta→Core)
- R3 reactive (no UniRx); LitMotion animations
- Feel/MMFeedbacks game feel; Nice Vibrations haptics wrapper
- Level load: phase 1 Resources; phase 2 Addressables (future)
- Audio: Unity Audio simple wrapper (Freesound / Sonniss GDC)
- MVVM for all UI (ViewModel + R3 ReactiveProperty/Command)
- Existing scene flow immutable; no new scenes unless phase 2 demands

## §I INTERFACES
- asset: level JSON — `rows`, `cols`, `rowClues[]`, `colClues[]`, `thermometers[][][x,y]`; source cell first, outlet last
- service: `ILevelService` — ECS-agnostic; owns parsed `LevelData`; injectable to systems & ViewModels; exposes `TryGetPredecessor(coord, out predecessor)` for fill validation
- api: `CoreFlow.Initialize()` → installs ECS world at `// INSTALL ECS WORLD HERE`
- api: `IInputHandlerService` cell tap → R3 signal → fill validation
- view: `LevelView` — MonoBehaviour grid container; owns `CellView[]`
- view: `CellView` — per-cell MonoBehaviour; renders fill state & channel shape
- view: `WinPopupView` — shown on win signal; displays score
- config: `CoreGameSceneRefs` — provides scene refs to ECS bootstrap

## §V INVARIANTS
V1: ∀ channel → filled cells contiguous from source; no gap ⊥
V2: cell C fillable ↔ ∀ cells between C & source already Filled
V3: level solved ↔ ∀ row/col clues satisfied & ∀ channels pass V1
V4: clue = exact count; overfill → invalid (≠ ≥ clue)
V5: puzzle has unique solution; no guessing required
V6: ECS world lifecycle ! Create → RegisterAll → Initialize → Update loop → Destroy; no step skipped
V7: outlet cell (last in channel list) fillable only when all prior cells Filled (V2 enforces)
V8: LevelConfig loaded via Resources phase 1; Addressables phase 2 (⊥ in phase 1)
V9: ∀ UI open/close → via ScreenService or PopupService; raw SetActive ⊥
V10: ∀ haptics → Nice Vibrations wrapper; direct Unity haptic API ⊥

## §T TASKS
id|status|task|cites
T1|x|define level JSON format & `LevelData` C# model; create one sample level JSON; define `ILevelService` interface|I.asset,I.service
T2|x|define ECS components: `GridCell{Vector2Int Coord}`, tag `Filled`|V1,V2
T3|x|define ECS world types: `GameWorldType:IWorldType`, `GameWorld:World<GameWorldType>`, `GameSystemsType:ISystemsType`, `GameSystems:GameWorld.Systems<GameSystemsType>`|V6
T4|x|install ECS world in `CoreFlow` (Create→RegisterAll→Initialize); wire `Tick()→GameSystems.Update()`; `Dispose()→GameWorld.Destroy()`|V6,I.api
T5|x|implement `LevelService : ILevelService`: load & parse level JSON (`TextAsset`), expose data & `TryGetPredecessor`; register in `CoreScope`|I.service,V1,V2
T6|.|`FillSystem : ISystem` — on fill signal: ask `ILevelService` for fill order, validate V2, add `Filled` tag|V1,V2
T7|.|`WinCheckSystem : ISystem` — after fill: query `Filled` count per row/col via `ILevelService` clues, check V3/V4; fire win R3 signal|V3,V4
T8|.|`RenderSyncSystem : ISystem` — query `Filled` changes → `CellView` update; LitMotion fill animation|V1
T9|.|wire `IInputHandlerService` cell tap → R3 → `FillSystem` input; spawn `GridCell` entities from `ILevelService` data on init|V2,I.api
T10|.|load `LevelConfig` via Resources phase 1; spawn cell entities into ECS world|V8
T11|.|`WinPopupView` subscription: win R3 signal → `PopupService.Show<WinPopupView>()`|V3,V9
T12|.|Feel/MMFeedbacks: fill feedback on `CellView`; win feedback on `WinPopupView`|V10
T13|.|audio: fill sound on fill success; win sound on win signal; via audio wrapper|-
T14|.|phase 2: swap Resources load (T10) for Addressables; key-based async load|V8

## §B BUGS
id|date|cause|fix
