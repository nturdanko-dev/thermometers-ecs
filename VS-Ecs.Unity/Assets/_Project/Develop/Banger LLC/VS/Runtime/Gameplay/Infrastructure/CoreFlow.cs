using System;
using VContainer;
using VContainer.Unity;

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
            // INSTALL ECS WORLD HERE
        }

        public void FixedTick()
        {
            
        }

        public void Tick()
        {
            
        }

        public void LateTick()
        {
            
        }

        public void Dispose()
        {
        }
    }
}