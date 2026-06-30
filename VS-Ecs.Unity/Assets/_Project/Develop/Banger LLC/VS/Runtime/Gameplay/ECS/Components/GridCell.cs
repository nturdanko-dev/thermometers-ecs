using FFS.Libraries.StaticEcs;
using UnityEngine;

namespace VS.Runtime.Core.ECS
{
    public struct GridCell : IComponent
    {
        public Vector2Int Coord;
    }
}
