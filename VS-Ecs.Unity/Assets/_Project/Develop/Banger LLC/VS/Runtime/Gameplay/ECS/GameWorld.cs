using FFS.Libraries.StaticEcs;

namespace VS.Runtime.Core.ECS
{
    public struct GameWorldType : IWorldType { }
    public abstract class GameWorld : World<GameWorldType> { }
    public struct GameSystemsType : ISystemsType { }
    public abstract class GameSystems : GameWorld.Systems<GameSystemsType> { }
}
