using UnityEngine;
using VContainer;
using VContainer.Unity;
using VS.Core.Configs.Features;
using VS.Runtime.Core.Infrastructure;
using VS.Runtime.Core.Interfaces;
using VS.Runtime.Core.Services;
using VS.Runtime.Core.UI;
using VS.Runtime.Core.Views;
using VS.Runtime.Services.Input;
using VS.Runtime.Services;
using VS.Runtime.Shared.UI;

namespace VS.Runtime.Core
{
    public sealed class CoreScope : LifetimeScope
    {
        [SerializeField] private InputHandlerService _inputHandler;
        [SerializeField] private CoreGameSceneRefs _refs;
        [SerializeField] private LevelView _levelView;
        [SerializeField] private ViewSourceConfig _popupSourceConfig;

        protected override void Configure(IContainerBuilder builder)
        {
            builder.RegisterInstance(_inputHandler);
            builder.RegisterInstance(_refs).As<ICoreGameSceneRefs, IUISceneReferences>();
            builder.RegisterInstance(_levelView).As<ILevel>();
            builder.Register<IRandomService, RandomService>(Lifetime.Singleton);
            builder.RegisterInstance(_popupSourceConfig).As<IViewSourceProvider>();
            builder.Register<IPopupService, PopupService>(Lifetime.Scoped);
            builder.Register<InputService>(Lifetime.Singleton).AsImplementedInterfaces();
            builder.Register<ILevelService, LevelService>(Lifetime.Singleton);
            builder.RegisterEntryPoint<CoreFlow>();

            //TODO: vm to factories
            builder.Register<ResultPopupViewModel>(Lifetime.Singleton).As<IInitializable, ResultPopupViewModel>();
        }
    }
}