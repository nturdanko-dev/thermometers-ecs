using System.Collections.Generic;
using UnityEngine;

namespace VS.Runtime.Core.Services
{
    public interface ILevelService
    {
        int Rows { get; }
        int Cols { get; }
        IReadOnlyList<int> RowClues { get; }
        IReadOnlyList<int> ColClues { get; }
        IReadOnlyList<IReadOnlyList<Vector2Int>> Thermometers { get; }

        // Returns the cell that must be Filled before coord can be filled.
        // Returns false if coord is the source (no predecessor).
        bool TryGetPredecessor(Vector2Int coord, out Vector2Int predecessor);
    }
}
