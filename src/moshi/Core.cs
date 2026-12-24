using System.Net;
using System.Text.Json.Serialization;
using System.Text.RegularExpressions;

namespace Moshi;

// ---- 問題データ（q_build.py が作る data/N?.json） ----
public class LevelData { public string Level { get; set; } = ""; public List<Item> Items { get; set; } = []; }
public class Item
{
    public string Title { get; set; } = "";
    public string Mean { get; set; } = "";
    public int No { get; set; }
    public Fill Fill { get; set; } = new();
    public Order Order { get; set; } = new();
}
/// <summary>空所補充。Q の【】に A が入る。X は [選択肢, 違う理由] が 3 つ。</summary>
public class Fill { public string Q { get; set; } = ""; public string A { get; set; } = ""; public List<string[]> X { get; set; } = []; public string T { get; set; } = ""; public string W { get; set; } = ""; }
/// <summary>並べ替え。S は [前, 一, 二, 三, 四, 後]（正しい順）。</summary>
public class Order { public string[] S { get; set; } = []; public string T { get; set; } = ""; public string W { get; set; } = ""; }

public enum Kind { Fill, Order }

/// <summary>出題中の 1 問。Choices は表示順で、値は元の番号（0〜3。空所補充は 0 が正解）。</summary>
public class Question(string level, Item item, Kind kind, Random rnd)
{
    public string Level => level;
    public Item Item => item;
    public Kind Kind => kind;
    public string Id => $"{level}-{item.No}-{(kind == Kind.Fill ? "f" : "o")}";
    public int[] Choices { get; } = ShuffleChoices(kind, rnd);
    public List<int> Picked { get; } = [];

    static int[] ShuffleChoices(Kind kind, Random rnd)
    {
        int[] a = [0, 1, 2, 3];
        do rnd.Shuffle(a); while (kind == Kind.Order && a.SequenceEqual([0, 1, 2, 3]));   // 並べ替えが最初から正しい順にならないように
        return a;
    }

    public string Text(int i) => kind == Kind.Order ? item.Order.S[i + 1] : i == 0 ? item.Fill.A : item.Fill.X[i - 1][0];
    public bool IsAnswered => Picked.Count == (kind == Kind.Fill ? 1 : 4);
    public bool IsCorrect => IsAnswered && (kind == Kind.Fill ? Picked[0] == 0 : Picked.SequenceEqual([0, 1, 2, 3]));

    /// <summary>選ぶ。空所補充は選び直し、並べ替えはもう一度押すと外れる。</summary>
    public void Pick(int i)
    {
        if (kind == Kind.Fill) { Picked.Clear(); Picked.Add(i); }
        else if (!Picked.Remove(i) && Picked.Count < 4) Picked.Add(i);
    }
}

// ---- 記録 ----
/// <summary>1 問の記録。Need は「復習」から外れるまでに続けて正解する回数。</summary>
public class Mark { public int Ok { get; set; } public int Ng { get; set; } public int Need { get; set; } }
public class ExamLog { public string Date { get; set; } = ""; public string Level { get; set; } = ""; public int Ok { get; set; } public int All { get; set; } public int Sec { get; set; } }
public class Progress
{
    public Dictionary<string, Mark> Marks { get; set; } = [];
    public List<ExamLog> Exams { get; set; } = [];
    public SortedSet<string> Flags { get; set; } = [];
    public string Level { get; set; } = "N3";
    public bool Furi { get; set; } = true;

    public void Record(Question q)
    {
        if (!Marks.TryGetValue(q.Id, out var m)) Marks[q.Id] = m = new();
        if (q.IsCorrect) { m.Ok++; if (m.Need > 0) m.Need--; }
        else { m.Ng++; m.Need = 2; }
    }
    public bool IsReview(string id) => Marks.TryGetValue(id, out var m) && m.Need > 0;
    public bool IsNew(string id) => !Marks.ContainsKey(id);

    public (int ok, int all) Total(string level)
    {
        var ms = Marks.Where(k => k.Key.StartsWith(level + "-")).Select(k => k.Value).ToList();
        return (ms.Sum(m => m.Ok), ms.Sum(m => m.Ok + m.Ng));
    }

    /// <summary>間違いのある文法を、正答率の低い順（同じなら間違いの多い順）に。</summary>
    public List<(Item item, int ok, int ng)> Weak(LevelData d) => d.Items
        .Select(i => { var ms = new[] { "f", "o" }.Select(k => Marks.GetValueOrDefault($"{d.Level}-{i.No}-{k}")).OfType<Mark>().ToList(); return (item: i, ok: ms.Sum(m => m.Ok), ng: ms.Sum(m => m.Ng)); })
        .Where(x => x.ng > 0).OrderBy(x => (double)x.ok / (x.ok + x.ng)).ThenByDescending(x => x.ng).ToList();
}

[JsonSourceGenerationOptions(PropertyNamingPolicy = JsonKnownNamingPolicy.CamelCase)]
[JsonSerializable(typeof(LevelData))]
[JsonSerializable(typeof(Progress))]
public partial class Json : JsonSerializerContext;

// ---- 出題 ----
public enum Source { Any, New, Review }
public static class Picker
{
    public const int ExamFill = 15, ExamOrder = 5, ExamMinutes = 20;

    static IEnumerable<Question> All(LevelData d, Random rnd) => d.Items.SelectMany(i => new[] { new Question(d.Level, i, Kind.Fill, rnd), new Question(d.Level, i, Kind.Order, rnd) });

    public static List<Question> Pool(LevelData d, Progress p, Kind? kind, Source src, Random rnd, int? no = null) => All(d, rnd)
        .Where(q => (kind is null || q.Kind == kind) && (no is null || q.Item.No == no)
                    && (src == Source.Any || (src == Source.New ? p.IsNew(q.Id) : p.IsReview(q.Id)))).ToList();

    public static List<Question> Practice(List<Question> pool, int count, Random rnd)
    {
        var a = pool.ToArray(); rnd.Shuffle(a);
        return a.Take(count).ToList();
    }

    /// <summary>模試。同じ文法は 2 回出さない。前半が空所補充、後半が並べ替え（本番と同じ順）。</summary>
    public static List<Question> Exam(LevelData d, Random rnd)
    {
        var a = d.Items.ToArray(); rnd.Shuffle(a);
        return [.. a.Take(ExamFill).Select(i => new Question(d.Level, i, Kind.Fill, rnd)),
                .. a.Skip(ExamFill).Take(ExamOrder).Select(i => new Question(d.Level, i, Kind.Order, rnd))];
    }
}

// ---- 表示 ----
public static partial class Html
{
    [GeneratedRegex(@"([一-龯々〆ヶ]+)\(([ぁ-ゖー]+)\)")] private static partial Regex Furi();
    [GeneratedRegex(@"&lt;(/?)(ruby|rt)&gt;")] private static partial Regex Tags();
    [GeneratedRegex(@"\*\*([^*]+)\*\*")] private static partial Regex Bold();
    [GeneratedRegex(@"^## (\d+)[^\n]*\n", RegexOptions.Multiline)] private static partial Regex Heads();

    /// <summary>漢字(かな) → ruby</summary>
    public static string Ruby(string s) => Furi().Replace(WebUtility.HtmlEncode(s), "<ruby>$1<rt>$2</rt></ruby>");
    public static string Plain(string s) => Furi().Replace(s, "$1");

    /// <summary>対訳の Markdown から、その番号の例文（日本語, 訳）を取り出す。</summary>
    public static List<(string jp, string cn)> Examples(string md, int no)
    {
        md = md.Replace("\r", "");
        var m = Heads().Matches(md).FirstOrDefault(m => int.Parse(m.Groups[1].Value) == no);
        if (m is null) return [];
        var start = m.Index + m.Length;
        var next = Heads().Match(md, start);
        var res = new List<(string, string)>(); string? jp = null;
        foreach (var raw in md[start..(next.Success ? next.Index : md.Length)].Split('\n'))
        {
            var l = raw.Replace("<br>", "").Trim();
            if (l.StartsWith("JP: ")) jp = l[4..];
            else if (l.StartsWith("CN: ") && jp is not null) { res.Add((Safe(jp), Safe(l[4..]))); jp = null; }
        }
        return res;
    }
    static string Safe(string s) => Bold().Replace(Tags().Replace(WebUtility.HtmlEncode(s), "<$1$2>"), "<b>$1</b>");
}
