using System.Collections.Generic;
using UnityEngine;
using VS.Runtime.Core;

namespace VS.Runtime.Core.Services
{
    public class LevelService : ILevelService
    {
        public int Rows { get; }
        public int Cols { get; }
        public IReadOnlyList<int> RowClues { get; }
        public IReadOnlyList<int> ColClues { get; }
        public IReadOnlyList<IReadOnlyList<Vector2Int>> Thermometers { get; }

        private readonly Dictionary<Vector2Int, (int thermometerIndex, int cellIndex)> _cellLookup;

        public LevelService()
        {
            var asset = Resources.Load<TextAsset>("Levels/level_01");
            var data = JsonUtility.FromJson<LevelData>(asset.text);

            Rows = data.rows;
            Cols = data.cols;
            RowClues = data.rowClues;
            ColClues = data.colClues;

            var thermometers = new List<IReadOnlyList<Vector2Int>>(data.thermometers.Length);
            _cellLookup = new Dictionary<Vector2Int, (int, int)>();

            for (var t = 0; t < data.thermometers.Length; t++)
            {
                var raw = data.thermometers[t].cells;
                var cells = new Vector2Int[raw.Length];

                for (var c = 0; c < raw.Length; c++)
                {
                    cells[c] = raw[c].ToVector2Int();
                    _cellLookup[cells[c]] = (t, c);
                }

                thermometers.Add(cells);
            }

            Thermometers = thermometers;
        }

        public bool TryGetPredecessor(Vector2Int coord, out Vector2Int predecessor)
        {
            if (!_cellLookup.TryGetValue(coord, out var entry) || entry.cellIndex == 0)
            {
                predecessor = default;
                return false;
            }

            predecessor = Thermometers[entry.thermometerIndex][entry.cellIndex - 1];
            return true;
        }
    }
}
