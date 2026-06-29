using System;
using VS.Runtime.Services;
using UnityEngine.SceneManagement;
using VContainer;
using VContainer.Unity;
using VS.Runtime.Utilities.Logging;

namespace VS.Runtime.Loading
{
    public class LoadingFlow : IStartable
    {
        private readonly ISceneService _sceneService;
        private readonly LifetimeScope _parent;

        [Inject]
        public LoadingFlow(ISceneService sceneService, LifetimeScope parent)
        {
            _sceneService = sceneService;
            _parent = parent;
        }

        public async void Start()
        {
            try
            {
                using (LifetimeScope.EnqueueParent(_parent.Parent))
                {
                    await _sceneService.LoadSceneAsync(RuntimeConstants.Scenes.Meta, LoadSceneMode.Additive);
                }

                await _sceneService.UnloadSceneAsync(RuntimeConstants.Scenes.Loading);
            }
            catch (Exception e)
            {
                Log.Loading.E("LoadingFlow.Start", e);
            }
        }
    }
}