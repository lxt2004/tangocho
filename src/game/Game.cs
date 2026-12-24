namespace Gomoku;

public enum Stone { None, Black, White }

/// <summary>五目並べの盤と勝敗。黒が先手、縦・横・斜めに 5 つ以上で勝ち（禁じ手なし）。</summary>
public class Game
{
    public const int Size = 15;
    static readonly (int dx, int dy)[] Directions = [(1, 0), (0, 1), (1, 1), (1, -1)];

    readonly Stone[,] board = new Stone[Size, Size];
    readonly List<(int X, int Y)> moves = [];

    public IReadOnlyList<(int X, int Y)> Moves => moves;
    public IReadOnlyList<(int X, int Y)> WinLine { get; private set; } = [];
    public Stone Winner { get; private set; }
    public bool IsDraw => Winner == Stone.None && moves.Count == Size * Size;
    public bool IsOver => Winner != Stone.None || IsDraw;
    public Stone Turn => moves.Count % 2 == 0 ? Stone.Black : Stone.White;
    public Stone this[int x, int y] => board[x, y];

    static bool Inside(int x, int y) => x is >= 0 and < Size && y is >= 0 and < Size;

    public bool Play(int x, int y)
    {
        if (IsOver || !Inside(x, y) || board[x, y] != Stone.None) return false;
        var stone = Turn;
        board[x, y] = stone;
        moves.Add((x, y));
        WinLine = FindLine(x, y, stone);
        if (WinLine.Count > 0) Winner = stone;
        return true;
    }

    public bool Undo()
    {
        if (moves.Count == 0) return false;
        var (x, y) = moves[^1];
        moves.RemoveAt(moves.Count - 1);
        board[x, y] = Stone.None;
        Winner = Stone.None;
        WinLine = [];
        return true;
    }

    List<(int, int)> FindLine(int x, int y, Stone stone)
    {
        foreach (var (dx, dy) in Directions)
        {
            int sx = x, sy = y;
            while (Inside(sx - dx, sy - dy) && board[sx - dx, sy - dy] == stone) { sx -= dx; sy -= dy; }
            var line = new List<(int, int)>();
            for (; Inside(sx, sy) && board[sx, sy] == stone; sx += dx, sy += dy) line.Add((sx, sy));
            if (line.Count >= 5) return line;
        }
        return [];
    }

    /// <summary>保存用。「112,113,…」（y * 15 + x）の形。</summary>
    public string Save() => string.Join(',', moves.Select(m => m.Y * Size + m.X));

    /// <summary>壊れたデータは、読めたところまでで止める。</summary>
    public static Game Load(string? text)
    {
        var game = new Game();
        foreach (var part in (text ?? "").Split(',', StringSplitOptions.RemoveEmptyEntries))
            if (!int.TryParse(part, out var n) || n < 0 || !game.Play(n % Size, n / Size)) break;
        return game;
    }
}
