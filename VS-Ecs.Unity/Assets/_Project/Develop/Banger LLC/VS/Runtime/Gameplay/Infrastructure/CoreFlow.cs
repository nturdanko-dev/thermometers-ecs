using System;
using FFS.Libraries.StaticEcs;
using VContainer;
using VContainer.Unity;
using VS.Runtime.Core.ECS;

namespace VS.Runtime.Core
{
    public class CoreFlow : IInitializable, IDisposable, ITickable, IFixedTickable, ILateTickable
    {
        private readonly IObjectResolver _objectResolver;

        public CoreFlow(IObjectResolver objectResolver)
        {
            _objectResolver = objectResolver;
        }

        public void Initialize()
        {
            GameWorld.Create(WorldConfig.Default());
            GameWorld.Types().RegisterAll();
            GameWorld.Initialize();

            GameSystems.Create();
            GameSystems.Initialize();
        }

        public void Tick() => GameSystems.Update();

        public void FixedTick() { }

        public void LateTick() { }

        public void Dispose() => GameWorld.Destroy();
    }
}
