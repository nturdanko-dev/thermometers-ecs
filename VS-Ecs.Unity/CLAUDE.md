## StaticEcs ECS Framework

This project uses [StaticEcs](https://github.com/Felid-Force-Studios/StaticEcs) — a static generic ECS framework for C#. Namespace: `FFS.Libraries.StaticEcs`.

Full reference: https://felid-force-studios.github.io/StaticEcs/llms.txt

### Setup Pattern
```csharp
public struct WT : IWorldType { }
public abstract class W : World<WT> { }
public struct GameSystems : ISystemsType { }
public abstract class GameSys : W.Systems<GameSystems> { }
```

### World Lifecycle
1. `W.Create(WorldConfig.Default())`
2. `W.Types().RegisterAll()` or manual registration
3. `W.Initialize()`
4. Work with entities and systems
5. `W.Destroy()`

### Critical Rules
- ALWAYS register component/tag/event/link types between `Create()` and `Initialize()`
- Entities are temporary handles; use `EntityGID` for persistent references across frames
- Query filters: `All<>`, `None<>`, `Any<>` with `And<>` and `Or<>` combinators
- Disabling requires the `IDisableable` marker interface on components
- `Add<T>()` is idempotent; `Set(value)` always overwrites
- World state lives in static generic classes — zero heap allocations by design
