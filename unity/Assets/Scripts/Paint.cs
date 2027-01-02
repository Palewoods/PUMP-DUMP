using System;
using System.Collections.Generic;
using UnityEngine;

#pragma warning disable 0649 // the lettering is filled in from its file

namespace PumpDump
{
    /// Draws the HUD's and menus' pictures and lettering on a screen 360 pixels tall (or 640 wide, if
    /// the window's narrower than that), blown up to fit. Only for use in OnGUI.
    public static class Paint
    {
        [Serializable] class Letter { public string c; public int x, w; }
        [Serializable] class Face { public string name; public int height, gap, space; public Letter[] letters; }
        [Serializable] class Faces { public Face[] fonts; }

        class Font
        {
            public Face face;
            public Texture2D picture;
            public readonly Letter[] at = new Letter[128];
        }

        static Dictionary<string, Font> fonts;
        static Dictionary<string, Texture2D> art;

        public static float Width { get; private set; }
        public static float Height { get; private set; }
        static float Scale => Mathf.Min(Screen.height / 360f, Screen.width / 640f);
        /// Everything's moved by this much; menus are laid out 640 wide and sit in the middle.
        static Vector2 origin;

        public static void Begin()
        {
            Width = Screen.width / Scale;
            Height = Screen.height / Scale;
            origin = Vector2.zero;
            GUI.matrix = Matrix4x4.Scale(new Vector3(Scale, Scale, 1));
            GUI.color = Color.white;
            Ready();
        }

        static void Ready()
        {
            if (art != null) return;
            art = new();
            foreach (var picture in Kit.I.art) art[picture.name] = picture;
            fonts = new();
            foreach (var face in JsonUtility.FromJson<Faces>(Kit.I.fonts.text).fonts)
            {
                var font = fonts[face.name] = new Font { face = face, picture = art["Font" + face.name] };
                foreach (var letter in face.letters) font.at[letter.c[0]] = letter;
            }
        }

        /// Lay things out 640 x 360 in the middle of whatever screen there is.
        public static void Middle() => origin = new Vector2(Mathf.Round((Width - 640) / 2), Mathf.Round((Height - 360) / 2));

        /// Where the mouse is, in the middle layout.
        public static Vector2 Mouse(Vector2 pixels) => new(pixels.x / Scale - (Screen.width / Scale - 640) / 2, (Screen.height - pixels.y) / Scale - (Screen.height / Scale - 360) / 2);

        static void Draw(Rect at, Texture picture, Rect part, Color tint)
        {
            GUI.color = tint;
            at.position += origin;
            GUI.DrawTextureWithTexCoords(at, picture, part);
            GUI.color = Color.white;
        }

        public static void Art(string name, float x, float y) => Art(name, x, y, Color.white);
        public static void Art(string name, float x, float y, Color tint) => Draw(new Rect(x, y, art[name].width, art[name].height), art[name], new Rect(0, 0, 1, 1), tint);

        /// A piece of a picture: `cut` in its pixels, from the top left.
        public static void Cut(string name, float x, float y, RectInt cut, Color? tint = null)
        {
            var p = art[name];
            Draw(new Rect(x, y, cut.width, cut.height), p, new Rect((float)cut.x / p.width, 1 - (float)cut.yMax / p.height, (float)cut.width / p.width, (float)cut.height / p.height), tint ?? Color.white);
        }

        /// One picture out of a sheet of them, in the middle of the screen and big enough to cover it, and `size` times that.
        public static void Cell(string name, int across, int down, int columns, int rows, float size, Vector2 off)
        {
            var p = art[name];
            float w = p.width / columns, h = p.height / rows, z = Mathf.Max(Width / w, Height / h) * size;
            Draw(new Rect((Width - w * z) / 2 + off.x * Width, (Height - h * z) / 2 + off.y * Height, w * z, h * z), p, new Rect((float)across / columns, 1 - (down + 1f) / rows, 1f / columns, 1f / rows), Color.white);
        }

        /// Over the whole screen, whatever its shape.
        public static void Cover(string name, float alpha = 1)
        {
            var was = origin;
            origin = Vector2.zero;
            Draw(new Rect(0, 0, Width, Height), art[name], new Rect(0, 0, 1, 1), new Color(1, 1, 1, alpha));
            origin = was;
        }

        public static void Shade(Color colour)
        {
            var was = origin;
            origin = Vector2.zero;
            Fill(0, 0, Width, Height, colour);
            origin = was;
        }

        public static void Fill(float x, float y, float w, float h, Color colour) => Draw(new Rect(x, y, w, h), Texture2D.whiteTexture, new Rect(0, 0, 1, 1), colour);

        public static void Picture(Texture picture, float x, float y) => Draw(new Rect(x, y, picture.width, picture.height), picture, new Rect(0, 0, 1, 1), Color.white);

        /// A soft lamp behind glass.
        public static void Glow(float x, float y, float size, Color colour) => Draw(new Rect(x - size / 2, y - size / 2, size, size), art["Glow"], new Rect(0, 0, 1, 1), colour);

        public static int Measure(string text, string font)
        {
            var f = fonts[font];
            var wide = -f.face.gap;
            foreach (var c in text) wide += (f.at[c & 127]?.w ?? f.face.space) + f.face.gap;
            return wide;
        }

        /// `align`: 0 starts at x, 0.5 centres on it, 1 ends there.
        public static void Text(string text, float x, float y, string font, Color ink, float align = 0, Color? under = null)
        {
            if (under is { } below) Text(text, x + 1, y + 1, font, below, align);
            var f = fonts[font];
            x = Mathf.Round(x - Measure(text, font) * align);
            foreach (var c in text)
            {
                var letter = f.at[c & 127];
                if (letter != null) Cut("Font" + font, x, y, new RectInt(letter.x, 0, letter.w, f.picture.height), ink);
                x += (letter?.w ?? f.face.space) + f.face.gap;
            }
        }

        static readonly Dictionary<(string, Color), Material> inks = new();

        /// Lettering to hang in the world, one unit high to a letter, facing back the way it was put.
        public static GameObject Sign(string text, string font, Color ink)
        {
            Ready();
            var f = fonts[font];
            float tall = f.picture.height, wide = f.picture.width;
            var (at, uv, corners) = (new List<Vector3>(), new List<Vector2>(), new List<int>());
            var rows = text.ToUpperInvariant().Split('\n');
            for (var i = 0; i < rows.Length; i++)
            {
                float x = -Measure(rows[i], font) / 2f, y = ((rows.Length - 1) / 2f - i) * tall * 1.35f - tall / 2;
                foreach (var c in rows[i])
                {
                    if (f.at[c & 127] is { } letter)
                    {
                        var k = at.Count;
                        at.AddRange(new Vector3[] { new(x, y), new(x, y + tall), new(x + letter.w, y + tall), new(x + letter.w, y) });
                        uv.AddRange(new Vector2[] { new(letter.x / wide, 0), new(letter.x / wide, 1), new((letter.x + letter.w) / wide, 1), new((letter.x + letter.w) / wide, 0) });
                        corners.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 });
                    }
                    x += (f.at[c & 127]?.w ?? f.face.space) + f.face.gap;
                }
            }
            var mesh = new Mesh { vertices = at.ConvertAll(p => p / tall).ToArray(), uv = uv.ToArray(), triangles = corners.ToArray(), colors = at.ConvertAll(_ => Color.white).ToArray() };
            mesh.RecalculateBounds();
            if (!inks.TryGetValue((font, ink), out var look) || !look)
            {
                look = inks[(font, ink)] = new Material(Kit.I.shade);
                look.SetTexture("_BaseMap", f.picture);
                look.SetColor("_BaseColor", ink);
            }
            var go = new GameObject("Sign");
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = look;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return go;
        }

        public static List<string> Wrap(string text, string font, int width)
        {
            var lines = new List<string>();
            var line = "";
            foreach (var word in text.ToUpperInvariant().Split(' '))
            {
                var longer = line == "" ? word : line + " " + word;
                if (line != "" && Measure(longer, font) > width)
                {
                    lines.Add(line);
                    line = word;
                }
                else line = longer;
            }
            lines.Add(line);
            return lines;
        }

        /// A number on counter drums.
        public static void Drums(int number, int digits, float x, float y, bool red = false)
        {
            var text = Mathf.Clamp(number, 0, 999).ToString().PadLeft(digits);
            for (var i = 0; i < text.Length; i++)
                Cut("Digits", x + i * 13, y, new RectInt((text[i] == ' ' ? 10 : text[i] - '0') * 12, red ? 16 : 0, 12, 16));
        }

        /// A heartbeat's height at `t` of the way through it.
        static float Beat(float t)
        {
            t = Mathf.Repeat(t, 1);
            float Bump(float at, float wide, float high) => high * Mathf.Exp(-(t - at) * (t - at) / (wide * wide));
            return Bump(0.18f, 0.03f, 0.14f) - Bump(0.27f, 0.012f, 0.16f) + Bump(0.3f, 0.014f, 1) - Bump(0.335f, 0.014f, 0.3f) + Bump(0.5f, 0.05f, 0.24f);
        }

        /// `beats` heartbeats across. With `sweep` (0..1) it's a screen: brightest where it's being drawn, fading behind.
        public static void Trace(float x, float y, int w, int h, float beats, float start, Color colour, float sweep = -1)
        {
            var last = float.NaN;
            for (var i = 0; i < w; i++)
            {
                var v = Mathf.Round(y + h * 0.72f - (beats > 0 ? Beat((float)i / w * beats + start) : 0) * h * 0.62f);
                float top = float.IsNaN(last) ? v : Mathf.Min(v, last), bottom = float.IsNaN(last) ? v : Mathf.Max(v, last);
                last = v;
                var c = colour;
                if (sweep >= 0)
                {
                    var age = Mathf.Repeat(sweep - (float)i / w, 1);
                    if (age > 0.94f) continue; // the gap ahead of the sweep
                    c.a *= 1 - 0.8f * age;
                    Fill(x + i, top - 1, 1, bottom - top + 3, new Color(c.r, c.g, c.b, c.a * 0.3f));
                }
                Fill(x + i, top, 1, bottom - top + 1, c);
            }
        }
    }
}
