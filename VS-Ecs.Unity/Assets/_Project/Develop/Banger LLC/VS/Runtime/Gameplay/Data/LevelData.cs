using System;
using UnityEngine;

namespace VS.Runtime.Core
{
    [Serializable]
    public class LevelData
    {
        public int rows;
        public int cols;
        public int[] rowClues;
        public int[] colClues;
        public ThermometerData[] thermometers;
    }

    [Serializable]
    public class ThermometerData
    {
        public CellCoord[] cells;
    }

    [Serializable]
    public class CellCoord
    {
        public int x;
        public int y;

        public Vector2Int ToVector2Int() => new Vector2Int(x, y);
    }
}
