using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace PumpDump
{
    /// Every screen that isn't play: tags to pick from, cards laid out on the mortuary slab, and a
    /// clipboard when you stop, die or get out. Mouse, keys or gamepad.
    public class Menu
    {
        public enum Screen { None, Title, Levels, HeartRate, Perk, Controls, Settings, Paused, Died, Upgrade, Cleared, Cheats, Credits }

        static readonly Color Ink = new Color32(30, 22, 20, 255), Faded = new Color32(84, 66, 56, 255), Red = new Color32(120, 14, 14, 255);
        static readonly Color Plain = new Color32(44, 30, 24, 255), Bone = new Color32(214, 200, 178, 255), Dark = new Color32(20, 14, 14, 255);
        static readonly Color Lit = new(0.95f, 0.35f, 0.28f), Dim = new Color32(186, 170, 148, 255);

        public Screen Current { get; private set; } = Screen.Title;
        public int Selected { get; set; }
        /// Where settings and controls go back to.
        Screen from = Screen.Title;
        string got;
        Vector2 mouse;
        int dragging = -1;
        /// Waiting for a key for the one that's chosen, on the controls screen.
        bool asking;
        /// Picking a heart for a run that hasn't begun, which will be the end of the one that's kept.
        bool fresh;
        /// Of the settings. On that screen the first thing is the row of pages, then the page's settings, then two tags.
        public int Page { get; set; }
        static Setting[] On(int page) => Settings.Pages[page].all;
        Setting Row(int i) => Current == Screen.Settings && i >= 1 && i <= On(Page).Length ? On(Page)[i - 1] : null;

        public void Show(Screen screen)
        {
            Current = screen;
            Selected = screen == Screen.HeartRate ? Game.I.TierIndex : 0;
            dragging = -1;
            asking = false;
        }

        public void Pause()
        {
            Game.I.Hold();
            Show(Screen.Paused);
        }

        bool Cards => Current is Screen.Levels or Screen.HeartRate or Screen.Perk or Screen.Upgrade;

        List<string> Tags()
        {
            var next = Levels.Next(Game.I.LevelIndex);
            return Current switch
            {
                Screen.Title when Run.Kept != null => new() { "CONTINUE", "NEW RUN", "LEVEL SELECT", "TRAINING", "CONTROLS", "SETTINGS", "CREDITS", "QUIT" },
                Screen.Title => new() { "PLAY", "LEVEL SELECT", "TRAINING", "CONTROLS", "SETTINGS", "CREDITS", "QUIT" },
                Screen.Paused => new() { "RESUME", "RESTART LEVEL", "CONTROLS", "SETTINGS", "MAIN MENU" },
                Screen.Died when Game.I.Saved => new() { "RETRY", "RESTART LEVEL", "NEW HEART RATE", "MAIN MENU" },
                Screen.Died => new() { "RETRY", "NEW HEART RATE", "MAIN MENU" },
                Screen.Cleared when next != 0 => new() { "NEXT LEVEL", "REPLAY", "MAIN MENU" },
                Screen.Cleared => new() { "MAIN MENU", "REPLAY" },
                Screen.Cheats => new() { "GOD MODE: " + (Cheats.God ? "ON" : "OFF"), "OPEN GATES: " + (Cheats.Free ? "ON" : "OFF"), "KILL EVERYONE", "BACK TO IT" },
                Screen.Credits => new() { "BACK" },
                _ => new(),
            };
        }

        int Count => Current switch
        {
            Screen.Levels => Levels.All.Length - 1, Screen.HeartRate => Kit.I.heart.tiers.Length, Screen.Perk => 3,
            Screen.Upgrade => Game.I.Offers.Count, Screen.Settings => On(Page).Length + 3, Screen.Controls => GameInput.Acts.Length + 2, _ => Tags().Count,
        };

        // ---- where things are, 640 x 360 ----

        /// How far apart cards lie: spread out, or overlapping when there are many.
        float Step => Mathf.Min((640 - 18 - 122) / Mathf.Max(Count - 1f, 1), Current == Screen.HeartRate ? 125 : 150);

        Rect Place(int i)
        {
            if (Current == Screen.Levels) return new Rect(5 + i * 90, 60 - (i == Selected ? 9 : 0), 90, 190); // shortcut: seven fill the screen, an eighth wants a second row
            if (Cards) return new Rect(Mathf.Round(320 - (Step * (Count - 1) + 122) / 2 + i * Step), 60 - (i == Selected ? 9 : 0), 122, 190);
            return Current switch
            {
                Screen.Title => new Rect(28 + (i == Selected ? 8 : 0), (Count > 7 ? 138 : 142) + i * (Count > 7 ? 25 : 28), 184, 33),
                Screen.Credits => Take,
                Screen.Settings when i == 0 => new Rect(120, 42, 4 * TabWidth, 22),
                Screen.Settings when Row(i) != null => new Rect(120, 74 + (i - 1) * 30, 400, 30),
                Screen.Controls when i < Count - 2 => new Rect(36 + i / Rows * 308, 44 + i % Rows * 20, 260, 20),
                Screen.Settings or Screen.Controls => new Rect(i == Count - 1 ? 326 : 130, 298, 184, 33),
                Screen.Paused or Screen.Cheats => new Rect(228 + (i == Selected ? 8 : 0), 136 + i * 29, 184, 33),
                _ => new Rect(228 + (i == Selected ? 8 : 0), 204 + i * 28, 184, 33),
            };
        }

        static readonly Rect Take = new(228, 278, 184, 33);
        const int TabWidth = 100;
        /// How many keys are listed in each of the two columns.
        static int Rows => (GameInput.Acts.Length + 1) / 2;
        /// Where a setting's syringe or choice is.
        const int Control = 316;

        // ---- input ----

        public void Update()
        {
            var k = Keyboard.current;
            var g = Gamepad.current;
            if (asking)
            {
                if (k?.escapeKey.wasPressedThisFrame == true || g?.startButton.wasPressedThisFrame == true) asking = false;
                else if (GameInput.Any() is { } key)
                {
                    GameInput.Bind(GameInput.Acts[Selected].act, key);
                    asking = false;
                    Sfx.Play("Click");
                }
                return;
            }
            bool On(UnityEngine.InputSystem.Controls.ButtonControl b) => b != null && b.wasPressedThisFrame;
            var back = On(k?.escapeKey) || On(g?.startButton) || (Current != Screen.None && On(g?.buttonEast));
            if (On(k?.backquoteKey) && Cheats.Allowed && Current is Screen.None or Screen.Paused or Screen.Cheats)
            {
                if (Current == Screen.Cheats) Resume();
                else
                {
                    Game.I.Hold();
                    Show(Screen.Cheats);
                }
                return;
            }
            if (Current == Screen.None)
            {
                if (back) Pause();
                return;
            }
            if (back)
            {
                Back();
                return;
            }
            var count = Count;
            int along = (On(k?.rightArrowKey) || On(k?.dKey) || On(g?.dpad.right) ? 1 : 0) - (On(k?.leftArrowKey) || On(k?.aKey) || On(g?.dpad.left) ? 1 : 0);
            int down = (On(k?.downArrowKey) || On(k?.sKey) || On(g?.dpad.down) ? 1 : 0) - (On(k?.upArrowKey) || On(k?.wKey) || On(g?.dpad.up) ? 1 : 0);
            if (along != 0 && Row(Selected) is { } row)
            {
                row.Turn(along);
                Sfx.Play("Click", 0.4f);
            }
            else if (along != 0 && Current == Screen.Settings && Selected == 0) Leaf((Page + along + 4) % 4);
            // Two columns, and the two tags under them.
            else if (along != 0 && Current == Screen.Controls) Select(Selected >= count - 2 ? count - 1 + count - 2 - Selected : (Selected + Rows) % (count - 2));
            else if (along + down != 0) Select((Selected + (along + down > 0 ? 1 : count - 1)) % count);

            if (Mouse.current is { } m && !Dev.Running) Point(m);
            for (var i = 0; i < Mathf.Min(count, 9) && Current is not (Screen.Settings or Screen.Controls); i++)
                if (On(k?[Key.Digit1 + i]))
                {
                    Pick(i);
                    return;
                }
            if (On(k?.enterKey) || On(k?.numpadEnterKey) || On(k?.spaceKey) || On(g?.buttonSouth)) Pick(Selected);
        }

        void Select(int i)
        {
            if (i == Selected) return;
            Selected = i;
            Sfx.Play("Click", 0.4f);
        }

        void Point(Mouse m)
        {
            var at = Paint.Mouse(m.position.ReadValue());
            var clicked = m.leftButton.wasPressedThisFrame;
            if (!m.leftButton.isPressed) dragging = -1;
            if (dragging >= 0) Row(dragging).Along = (at.x - Control - 29) / 91;
            // Only follow the mouse when it moves, so it doesn't fight the keys.
            else if (clicked || (at - mouse).sqrMagnitude > 0.5f)
            {
                var over = -1;
                // The one on top first: the chosen card, then from the right.
                if (Place(Selected).Contains(at)) over = Selected;
                else for (var i = Count - 1; i >= 0 && over < 0; i--) if (Place(i).Contains(at)) over = i;
                if (over >= 0) Select(over);
                if (clicked && Cards && Take.Contains(at)) over = Selected;
                if (clicked && over >= 0)
                {
                    if (Row(over) is not { } row)
                    {
                        if (Current == Screen.Settings && over == 0) Leaf(Mathf.Clamp((int)(at.x - Place(0).x) / TabWidth, 0, 3));
                        else Pick(over);
                    }
                    else if (row.Slides)
                    {
                        if (at.x > Control) dragging = over;
                    }
                    else
                    {
                        row.Turn(at.x > Control && at.x < Control + 75 ? -1 : 1);
                        Sfx.Play("Click");
                    }
                }
            }
            mouse = at;
        }

        void Leaf(int page)
        {
            Page = page;
            Selected = 0;
            Sfx.Play("Click");
        }

        // ---- choices ----

        void Back()
        {
            switch (Current)
            {
                case Screen.Levels or Screen.HeartRate: Show(Screen.Title); break;
                case Screen.Perk: Show(Screen.HeartRate); break;
                case Screen.Controls or Screen.Settings or Screen.Credits: Show(from); break;
                case Screen.Paused or Screen.Cheats: Resume(); break;
            }
        }

        void Resume()
        {
            Show(Screen.None);
            Game.I.Carry();
        }

        void Open(Screen screen)
        {
            from = Current;
            Show(screen);
        }

        /// The beginning of a run: no upgrades, then how fast the heart beats.
        void Fresh(int level)
        {
            Game.I.Upgrades = new Upgrades();
            Game.I.Secrets.Clear();
            Game.I.Forget();
            Game.I.Woken = Game.I.Hyped = false;
            Game.I.Opened = 0;
            Game.I.LevelIndex = level;
            fresh = level != Levels.Training;
            Show(Screen.HeartRate);
        }

        public void Pick(int i)
        {
            var game = Game.I;
            Sfx.Play("Click");
            if (Current == Screen.Title && Run.Kept != null && i-- == 0)
            {
                game.Continue();
                return;
            }
            switch (Current)
            {
                case Screen.Title when i == 0: Fresh(1); break;
                case Screen.Title when i == 1: Show(Screen.Levels); break;
                case Screen.Title when i == 2: Fresh(Levels.Training); break;
                case Screen.Title when i == 3: Open(Screen.Controls); break;
                case Screen.Title when i == 4: Open(Screen.Settings); break;
                case Screen.Title when i == 5: Open(Screen.Credits); break;
                case Screen.Title: Application.Quit(); break;
                case Screen.Credits: Back(); break;
                case Screen.Levels: Fresh(i + 1); break;
                case Screen.HeartRate:
                    game.TierIndex = i;
                    game.Perk = Perk.None;
                    // The fastest also gets a perk.
                    if (i == Kit.I.heart.tiers.Length - 1) Show(Screen.Perk);
                    else game.Retry();
                    break;
                case Screen.Perk:
                    game.Perk = (Perk)(i + 1);
                    game.Retry();
                    break;
                case Screen.Controls when i < Count - 2: asking = true; break;
                case Screen.Controls when i == Count - 2: GameInput.Unbind(); break;
                case Screen.Controls: Back(); break;
                case Screen.Settings when i == 0: Leaf((Page + 1) % 4); break;
                case Screen.Settings when Row(i) is { } row:
                    if (!row.Slides) row.Turn(1);
                    break;
                case Screen.Settings when i == Count - 2: foreach (var one in On(Page)) one.Reset(); break;
                case Screen.Settings: Back(); break;
                case Screen.Cheats when i == 0: Cheats.God = !Cheats.God; break;
                case Screen.Cheats when i == 1: Cheats.Free = !Cheats.Free; break;
                case Screen.Cheats:
                    Resume();
                    if (i == 2) Cheats.Kill();
                    break;
                case Screen.Paused when i == 0: Resume(); break;
                case Screen.Paused when i == 1: game.Play(); break;
                case Screen.Paused when i == 2: Open(Screen.Controls); break;
                case Screen.Paused when i == 3: Open(Screen.Settings); break;
                case Screen.Died when i == 0: game.Retry(); break;
                case Screen.Died when i == 1 && game.Saved: game.Play(); break;
                case Screen.Died when i == Count - 2:
                    fresh = false;
                    Show(Screen.HeartRate);
                    break;
                case Screen.Upgrade:
                    var offer = game.Offers[i];
                    game.Upgrades.Take(offer);
                    got = offer.name;
                    game.Keep(Levels.Next(game.LevelIndex));
                    Show(Screen.Cleared);
                    break;
                case Screen.Cleared when Levels.Next(game.LevelIndex) is var next && next != 0 && i == 0:
                    game.LevelIndex = next;
                    got = null;
                    game.Play();
                    break;
                case Screen.Cleared when i == 1:
                    got = null;
                    game.Play();
                    break;
                case Screen.Paused or Screen.Died or Screen.Cleared:
                    got = null;
                    Show(Screen.Title);
                    break;
            }
        }

        // ---- drawing ----

        public void Draw()
        {
            var game = Game.I;
            switch (Current)
            {
                case Screen.Title:
                    Paint.Cover("Slab");
                    Paint.Art("Logo", 36, 12);
                    Labels();
                    Paint.Picture(Held.Portrait, 330, 131);
                    Paint.Text($"DEMO {Application.version}", 622, 338, "Small", Dim, 1, Dark);
                    break;
                case Screen.Levels:
                    Table("WHERE ARE THEY?");
                    for (var i = 0; i < Count; i++) if (i != Selected) LevelCard(i);
                    LevelCard(Selected);
                    var about = Paint.Wrap(Levels.All[Selected + 1].blurb, "Small", 420);
                    for (var i = 0; i < about.Count; i++) Paint.Text(about[i], 320, 254 + i * 11, "Small", Bone, 0.5f, Dark);
                    TakeIt("THIS ONE");
                    break;
                case Screen.HeartRate:
                    Table("HOW FAST DOES IT BEAT?");
                    Paint.Text("FASTER HITS HARDER, BUT YOU'LL BE SQUEEZING IT MORE. FIRST TIME DEAD? TAKE STEADY", 320, 37, "Small", Bone, 0.5f, Dark);
                    for (var i = 0; i < Count; i++) if (i != Selected) HeartCard(i);
                    HeartCard(Selected);
                    var tier = Kit.I.heart.tiers[Selected];
                    Paint.Text(tier.assist > 0 ? $"RELOADS {(1 - tier.reload) * 100:0}% FASTER.  SHOTS {(1 - tier.spread) * 100:0}% TIGHTER.  AIM HELP {tier.assist:0.0}" : "NO HELP AT ALL, AND PLENTY OF TIME BETWEEN BEATS", 320, 258, "Small", Bone, 0.5f, Dark);
                    TakeIt(Selected == Count - 1 ? "PICK A PERK" : "TAKE IT");
                    if (fresh && Run.Kept is { } kept) Paint.Text($"THIS ENDS THE RUN YOU LEFT IN {Levels.All[kept.level].name}. ESC TO GO BACK", 320, 324, "Small", Lit, 0.5f, Dark);
                    break;
                case Screen.Perk:
                    Table("A HEART THIS FAST DOES MORE");
                    for (var i = 0; i < 3; i++) if (i != Selected) PerkCard(i);
                    PerkCard(Selected);
                    TakeIt("TAKE IT");
                    break;
                case Screen.Upgrade:
                    Table("PICK SOMETHING OFF THE DEAD");
                    var offers = game.Offers;
                    for (var i = 0; i < offers.Count; i++) if (i != Selected) OfferCard(i, offers[i]);
                    OfferCard(Selected, offers[Selected]);
                    TakeIt("TAKE IT");
                    break;
                case Screen.Controls:
                    if (from == Screen.Paused) Paint.Shade(new Color(0.03f, 0.01f, 0.02f, 0.75f));
                    else Table("");
                    Paint.Text("CONTROLS", 320, 14, "Head", Bone, 0.5f, Dark);
                    for (var i = 0; i < Count - 2; i++)
                    {
                        var (act, what, _) = GameInput.Acts[i];
                        var at = Place(i);
                        var chosen = i == Selected;
                        if (chosen) Paint.Fill(at.x - 6, at.y, at.width + 12, 19, new Color(0, 0, 0, 0.35f));
                        Paint.Text(what, at.x, at.y + 4, "Body", chosen ? Lit : Bone, 0, Dark);
                        var none = GameInput.Of(act).Length == 0;
                        Paint.Text(chosen && asking ? Mathf.Repeat(Time.unscaledTime, 0.6f) < 0.4f ? "PRESS SOMETHING" : "" : GameInput.Name(act, true), at.xMax, at.y + 4, "Body", chosen || none ? Lit : Dim, 1, Dark);
                    }
                    Label("PUT IT BACK", Place(Count - 2), Selected == Count - 2);
                    Label("DONE", Place(Count - 1), Selected == Count - 1);
                    Paint.Text(asking ? "ESC TO LEAVE IT AS IT WAS" : "ESC PAUSES. HYPER ONLY WORKS WITH YOUR HEART OUT. A GAMEPAD WORKS AS WELL", 320, 338, "Small", Dim, 0.5f, Dark);
                    break;
                case Screen.Settings:
                    // From a pause you can see what you're changing.
                    if (from == Screen.Paused) Paint.Shade(new Color(0.03f, 0.01f, 0.02f, 0.6f));
                    else Table("");
                    Paint.Text("SETTINGS", 320, 14, "Head", Bone, 0.5f, Dark);
                    for (var i = 0; i < 4; i++)
                    {
                        var x = 120 + (i + 0.5f) * TabWidth;
                        Paint.Text(Settings.Pages[i].name, x, 45, "Head", i == Page ? Lit : Dim, 0.5f, Dark);
                        if (i == Page) Paint.Fill(x - 36, 64, 72, Selected == 0 ? 2 : 1, Lit);
                    }
                    for (var i = 1; i <= On(Page).Length; i++) Line(i);
                    Label("PUT IT BACK", Place(Count - 2), Selected == Count - 2);
                    Label("DONE", Place(Count - 1), Selected == Count - 1);
                    break;
                case Screen.Paused:
                    Paint.Shade(new Color(0.03f, 0.01f, 0.02f, 0.55f));
                    Paint.Art("Clipboard", 148, 62);
                    Paint.Text("PAUSED", 320, 98, "Ink", Red, 0.5f);
                    if (Penitent.Met)
                    {
                        Paint.Art("Mask", 511, 92);
                        Paint.Text("GOD'S MASK", 565, 236, "Body", Bone, 0.5f, Dark);
                    }
                    Labels();
                    break;
                case Screen.Cheats:
                    Paint.Shade(new Color(0.03f, 0.01f, 0.02f, 0.55f));
                    Paint.Art("Clipboard", 148, 62);
                    Paint.Text("CHEATS", 320, 98, "Ink", Red, 0.5f);
                    Labels();
                    break;
                case Screen.Died:
                    Paint.Cover("Flatline");
                    Report("DEAD AGAIN", ("CAUSE", game.Cause), ("TIME", Hud.Clock(game.Clock)), (game.Level.toll, game.LevelIndex == Levels.Training ? game.Kills.ToString() : $"{Mathf.Max(game.Hunters - game.Left, 0)} OF {game.Hunters}"));
                    break;
                case Screen.Cleared:
                    Paint.Shade(new Color(0.03f, 0.01f, 0.02f, 0.45f));
                    var next = Levels.Next(game.LevelIndex);
                    var lines = new List<(string, string)> { ("TIME", Hud.Clock(game.Clock)), (game.Level.toll, game.Kills.ToString()), ("SECRETS", game.Level.Hidden == 0 ? "NONE HERE" : $"{game.SecretsFound} OF {game.Level.Hidden}") };
                    if (got != null) lines.Add(("TOOK", got));
                    else if (next != 0) lines.Add(("NEXT", Levels.All[next].name));
                    Report(game.Errand ? game.Errand.Done : game.Level.done, lines.ToArray());
                    if (next != 0) break;
                    Paint.Text("YOU'RE ON YOUR WAY TO HIM. SO IS YOUR HEART", 320, 183, "Small", Ink, 0.5f);
                    Paint.Text("THE REST IS STILL BEING DUG UP. THANK YOU FOR PLAYING", 320, 192, "Small", Ink, 0.5f);
                    break;
                case Screen.Credits:
                    Table("WHO TO BLAME");
                    Paint.Text("A GAME BY PALEWOODS", 320, 62, "Head", Lit, 0.5f, Dark);
                    for (var i = 0; i < Blame.Length; i++)
                    {
                        Paint.Text(Blame[i].what, 306, 104 + i * 22, "Body", Dim, 1, Dark);
                        Paint.Text(Blame[i].who, 334, 104 + i * 22, "Body", Bone, 0, Dark);
                    }
                    Paint.Text("MORROW FREIGHT ISN'T A REAL COMPANY. PLEASE DON'T SEND THEM YOUR CV", 320, 244, "Small", Dim, 0.5f, Dark);
                    Labels();
                    break;
            }
        }

        static readonly (string what, string who)[] Blame =
        {
            ("GUITARS, BASSES AND DRUMS", "KARORYFER SAMPLES"), ("RECORDINGS OF EVERYTHING ELSE", "THE PEOPLE OF OPENGAMEART.ORG"),
            ("LETTERING ON THE SIGNS", "FIRA MONO, BY MOZILLA"), ("MADE WITH", "UNITY AND BLENDER"), ("THE SOURCE", "GITHUB.COM/PALEWOODS/PUMP-DUMP"),
        };

        static void Table(string heading)
        {
            Paint.Cover("Slab");
            Paint.Text(heading, 320, 16, "Head", Bone, 0.5f, Dark);
        }

        static void Report(string heading, params (string what, string which)[] lines)
        {
            Paint.Art("Clipboard", 148, 62);
            var wide = Paint.Measure(heading, "Ink") > 290; // it has to go on the paper
            Paint.Text(heading, 320, wide ? 108 : 100, wide ? "Head" : "Ink", Red, 0.5f);
            for (var i = 0; i < lines.Length; i++)
            {
                Paint.Text(lines[i].what, 190, 140 + i * 15, "Body", Faded);
                Paint.Text(lines[i].which, 456, 140 + i * 15, "Body", Ink, 1);
            }
            Game.I.Menu.Labels();
        }

        void Labels()
        {
            var tags = Tags();
            for (var i = 0; i < tags.Count; i++) if (tags[i] != "") Label(tags[i], Place(i), i == Selected);
        }

        static void Label(string text, Rect at, bool chosen)
        {
            Paint.Cut("Tag", at.x, at.y, new RectInt(0, chosen ? 33 : 0, 184, 33));
            Paint.Text(text, at.x + 62, at.y + 8, "Body", chosen ? Red : Plain);
        }

        static void TakeIt(string text) => Label(text, Take, true);

        /// A blank card and its heading. Returns where it is.
        Rect Card(int i, string heading)
        {
            var at = Place(i);
            var chosen = i == Selected;
            // A narrower one has its middle taken out.
            int wide = (int)at.width, left = wide / 2, from_ = chosen ? 122 : 0;
            Paint.Cut("Card", at.x, at.y, new RectInt(from_, 0, left, 190));
            Paint.Cut("Card", at.x + left, at.y, new RectInt(from_ + 122 - wide + left, 0, wide - left, 190));
            var big = Paint.Measure(heading, "Head") < wide - 26;
            Paint.Text(heading, at.x + left, at.y + (big ? 38 : 40), big ? "Head" : Paint.Measure(heading, "Body") < wide - 14 ? "Body" : "Small", chosen ? Red : Ink, 0.5f);
            return at;
        }

        static void Note(string text, float x, float y)
        {
            foreach (var line in Paint.Wrap(text, "Small", 86))
            {
                Paint.Text(line, x, y, "Small", Ink);
                y += 11;
            }
        }

        void LevelCard(int i)
        {
            var level = Levels.All[i + 1];
            var at = Card(i, level.name);
            Paint.Fill(at.x + 5, at.y + 58, 80, 92, Plain);
            Paint.Art("Level" + (i + 1), at.x + 6, at.y + 59);
            Paint.Text("PEOPLE", at.x + 7, at.y + 162, "Small", Faded);
            Paint.Text(level.hunters.Length.ToString(), at.x + 83, at.y + 157, "Head", Red, 1);
        }

        void HeartCard(int i)
        {
            var tier = Kit.I.heart.tiers[i];
            var at = Card(i, tier.name);
            Paint.Art("Strip", at.x + 7, at.y + 56);
            Paint.Trace(at.x + 10, at.y + 60, 100, 30, tier.bpm / 36f, 0, new Color32(60, 20, 24, 255));
            Paint.Text(tier.bpm.ToString(), at.x + 16, at.y + 102, "Head", Ink);
            Paint.Text("BPM", at.x + 20 + Paint.Measure(tier.bpm.ToString(), "Head"), at.y + 109, "Small", Faded);
            var rows = new[] { ("LASTS", $"{tier.lasts:0} S"), ("DAMAGE", $"X{tier.damage:0.##}"), ("SPEED", $"X{tier.speed:0.##}"), ("HEALTH", $"{tier.health:0}") };
            for (var r = 0; r < rows.Length; r++)
            {
                Paint.Text(rows[r].Item1, at.x + 16, at.y + 126 + r * 12, "Small", Faded);
                Paint.Text(rows[r].Item2, at.x + 104, at.y + 126 + r * 12, "Small", Ink, 1);
            }
        }

        void PerkCard(int i)
        {
            var at = Card(i, HeartRules.Name((Perk)(i + 1)));
            Note(HeartRules.Describe((Perk)(i + 1), Kit.I.heart), at.x + 16, at.y + 62);
        }

        void OfferCard(int i, Upgrades.Offer offer)
        {
            var at = Card(i, offer.thing);
            var y = at.y + 60;
            foreach (var line in Paint.Wrap(offer.name, "Body", 90))
            {
                Paint.Text(line, at.x + 16, y, "Body", Red);
                y += 13;
            }
            Note(offer.what, at.x + 16, y + 5);
            Paint.Text($"{offer.level} OF {Upgrades.MaxLevel}", at.x + 16, at.y + 163, "Small", Faded);
        }

        /// A setting: a syringe, push the plunger in for less, or one of a few words with an arrow either side.
        void Line(int i)
        {
            var at = Place(i);
            var row = Row(i);
            var chosen = i == Selected;
            var ink = chosen ? Lit : Bone;
            if (chosen) Paint.Fill(at.x - 8, at.y - 1, at.width + 16, 28, new Color(0, 0, 0, 0.35f));
            Paint.Text(row.name, at.x, at.y + 7, "Body", ink, 0, Dark);
            if (row.Slides)
            {
                var long_ = Mathf.RoundToInt(91 * row.Along);
                if (long_ > 0) Paint.Cut("SyringeBlood", Control + 29, at.y + 5, new RectInt(0, 0, long_, 11));
                Paint.Art("Plunger", Control + 29 + long_, at.y);
                Paint.Art("Syringe", Control, at.y);
                Paint.Text(row.Says, Control - 4, at.y + 7, "Body", ink, 1, Dark);
                return;
            }
            Paint.Text(row.Says, Control + 75, at.y + 7, "Body", ink, 0.5f, Dark);
            if (row == Settings.Crosshair) Hud.Aim(Control - 42, at.y - 4);
            for (var n = 0; n < 5; n++)
            {
                Paint.Fill(Control + 8 + n, at.y + 11 - n, 1, 2 * n + 1, ink);
                Paint.Fill(Control + 142 - n, at.y + 11 - n, 1, 2 * n + 1, ink);
            }
        }
    }
}
