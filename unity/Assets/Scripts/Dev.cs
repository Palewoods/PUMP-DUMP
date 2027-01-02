using System;
using System.Collections;
using UnityEngine;

namespace PumpDump
{
    /// What the console (the key under Escape) turns on, until you quit.
    public static class Cheats
    {
        /// Only for whoever starts the game with -cheats (Cheats.cmd does): everybody else has to play it.
        public static readonly bool Allowed = Dev.Running || Application.isEditor || Array.IndexOf(Environment.GetCommandLineArgs(), "-cheats") >= 0;

        /// Nothing hurts you, not even your own heart stopping.
        public static bool God;
        /// Every gate and way out's open.
        public static bool Free;

        /// Everybody there is, or only the staff.
        public static void Kill(bool bosses = true, Wound wound = Wound.Blast)
        {
            for (var i = Target.All.Count - 1; i >= 0; i--) if (bosses || Target.All[i] is Hunter) Target.All[i].Damage(9999, Vector3.forward, wound);
        }
    }

    /// Plays the game by script, for testing: set PUMPDUMP_SCRIPT to commands separated by semicolons,
    /// such as "start 1 3; wait 1; hold Fire 0.5; shot C:/shots/yard.png; quit".
    public static class Dev
    {
        public static readonly bool Running = !string.IsNullOrEmpty(Environment.GetEnvironmentVariable("PUMPDUMP_SCRIPT"));
        public static bool Safe { get; private set; }

        public static void Begin(Game game)
        {
            var script = Environment.GetEnvironmentVariable("PUMPDUMP_SCRIPT");
            if (string.IsNullOrEmpty(script)) return;
            Safe = true;
            game.StartCoroutine(Run(game, script));
        }

        static IEnumerator Run(Game game, string script)
        {
            yield return null;
            foreach (var line in script.Split(';', StringSplitOptions.RemoveEmptyEntries))
            {
                var words = line.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                if (words.Length == 0) continue;
                float N(int i, float otherwise = 0) => i < words.Length ? float.Parse(words[i], System.Globalization.CultureInfo.InvariantCulture) : otherwise;
                Act Which() => (Act)Enum.Parse(typeof(Act), words[1]);
                switch (words[0])
                {
                    case "start": // level, heart rate, perk
                        (game.LevelIndex, game.TierIndex, game.Perk) = ((int)N(1), (int)N(2), (Perk)(int)N(3));
                        game.Woken = true;
                        game.Opened = game.LevelIndex;
                        game.Play();
                        break;
                    case "wake": // from the very beginning; heart rate
                        (game.LevelIndex, game.TierIndex, game.Woken) = (Levels.Forest, (int)N(1), false);
                        game.Play();
                        break;
                    case "admit": // the hospital, from the beginning
                        (game.LevelIndex, game.TierIndex, game.Woken, game.Opened) = (Levels.Hospital, (int)N(1), true, 0);
                        game.Play();
                        yield return null;
                        if (words.Length > 2) UnityEngine.Object.FindAnyObjectByType<Admission>().Go((Admission.Part)(int)N(2)); // from this far into it
                        break;
                    case "at": game.Player.Place(new Vector3(N(1), N(2), N(3)), N(4) * Mathf.Deg2Rad, N(5) * Mathf.Deg2Rad); break;
                    case "continue": Debug.Log($"DEV continue: {game.Continue()}"); break;
                    case "onbeat": // squeezes just as the next beat lands
                        while (game.Heart.sinceBeat > 0.03f) yield return null;
                        GameInput.Press(Which());
                        break;
                    case "retry": game.Retry(); break;
                    case "city": game.City.Skip((City.Stage)(int)N(1)); break;
                    case "floor": game.Tower.Skip((int)N(1)); break;
                    case "errand": game.Errand.Skip((int)N(1)); break; // part of the way, or 1 for all of it
                    case "customer": game.Customer.Skip(N(1) == 1); break; // to the fight, or 1 for the end of it
                    case "press": GameInput.Press(Which()); break;
                    case "type": // a real key, for the screen that asks for one
                        var board = UnityEngine.InputSystem.Keyboard.current ?? UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Keyboard>();
                        UnityEngine.InputSystem.InputSystem.QueueStateEvent(board, new UnityEngine.InputSystem.LowLevel.KeyboardState((UnityEngine.InputSystem.Key)Enum.Parse(typeof(UnityEngine.InputSystem.Key), words[1])));
                        yield return null;
                        UnityEngine.InputSystem.InputSystem.QueueStateEvent(board, new UnityEngine.InputSystem.LowLevel.KeyboardState());
                        yield return null;
                        break;
                    case "hold":
                        GameInput.Press(Which());
                        GameInput.Script[(int)Which()] = true;
                        yield return new WaitForSeconds(N(2));
                        GameInput.Script[(int)Which()] = false;
                        break;
                    case "down": GameInput.Press(Which()); GameInput.Script[(int)Which()] = true; break;
                    case "up": GameInput.Script[(int)Which()] = false; break;
                    case "move": GameInput.ScriptMove = new Vector2(N(1), N(2)); break;
                    case "wait": yield return new WaitForSecondsRealtime(N(1)); break;
                    case "menu": game.Hold(); game.Menu.Show((Menu.Screen)Enum.Parse(typeof(Menu.Screen), words[1])); break;
                    case "pick": game.Menu.Pick((int)N(1)); break;
                    case "select": game.Menu.Selected = (int)N(1); break;
                    case "mortal": Safe = false; break;
                    case "hurt": Safe = false; game.HurtPlayer(N(1)); Safe = true; break;
                    case "blood": game.Heart.blood = N(1); break;
                    case "set": // a setting's key, and what to
                        foreach (var (_, all) in Settings.Pages) foreach (var one in all) if (one.key == words[1]) one.Value = N(2);
                        break;
                    case "page": game.Menu.Page = (int)N(1); break;
                    case "upgrade": game.Upgrades.Take(new Upgrades.Offer { weapon = (WeaponKind)(int)N(1) }); break;
                    case "arm": for (var i = 0; i < 5; i++) game.Weapons.Take((WeaponKind)i); break;
                    case "odd": game.Weapons.Take(Odd.Of(words[1]), words[1]); break;
                    case "boom": Fx.I.Explosion(new Vector3(N(1), N(2), N(3)), 260); break;
                    case "kill": Cheats.Kill(N(1) > 1, N(1) > 0 ? Wound.Blast : Wound.Blade); break;
                    case "rouse": foreach (var t in Target.All) if (t is Hunter) t.Damage(1, Vector3.forward, Wound.Blade); break;
                    case "who": foreach (var t in Target.All) if (t is Hunter h && h.Alive) Debug.Log($"DEV who {h.name}: at {h.Feet} angry {h.Angry} from you {Vector3.Distance(h.Feet, game.Player.State.position):0}"); break;
                    case "say":
                        var s = game.Player.State;
                        Debug.Log($"DEV {line.Trim()}: at {s.position} going {s.velocity} ground {s.onGround} wall {s.wall?.kind} health {game.Health.current:0} blood {game.Heart.blood:0.00} left {game.Left} kills {game.Kills} loaded {game.Weapons.Gun.loaded} fps {1 / Time.smoothDeltaTime:0} holding {Weapons.Name(game.Weapons.current)} pull {game.Heart.pull:0.00} dying {game.Dying} perfects {game.Heart.perfects} level {game.LevelIndex} asked {game.Prompt} screen {game.Menu.Current} music {game.Music.Now}");
                        break;
                    case "shot":
                        yield return new WaitForEndOfFrame();
                        ScreenCapture.CaptureScreenshot(words[1]);
                        yield return null;
                        yield return null;
                        break;
                    case "film": // folder, seconds[, act]: thirty pictures to every second of the game, however long they take, and the sound to go with
                        // them (sound.raw: 32-bit floats, stereo)
                        System.IO.Directory.CreateDirectory(words[1]);
                        Time.captureDeltaTime = 1 / 30f;
                        AudioRenderer.Start();
                        using (var sound = System.IO.File.Create(words[1] + "/sound.raw"))
                        for (var i = 0; i < N(2) * 30; i++)
                        {
                            if (words.Length > 3 && i % 18 == 0) GameInput.Press((Act)Enum.Parse(typeof(Act), words[3])); // and something to keep pressing
                            yield return new WaitForEndOfFrame();
                            using (var heard = new Unity.Collections.NativeArray<float>(AudioRenderer.GetSampleCountForCaptureFrame() * 2, Unity.Collections.Allocator.Temp))
                            {
                                AudioRenderer.Render(heard);
                                sound.Write(heard.Reinterpret<byte>(4).ToArray());
                            }
                            var frame = ScreenCapture.CaptureScreenshotAsTexture();
                            System.IO.File.WriteAllBytes($"{words[1]}/{i:000}.jpg", frame.EncodeToJPG(88));
                            UnityEngine.Object.Destroy(frame);
                        }
                        AudioRenderer.Stop();
                        Time.captureDeltaTime = 0;
                        break;
                    case "quit": Application.Quit(); yield break;
                    default: Debug.LogError("DEV: what is " + words[0] + "?"); break;
                }
            }
        }
    }
}
