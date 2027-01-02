using System.Linq;
using NUnit.Framework;
using UnityEngine;

namespace PumpDump
{
    /// Every level is built and checked with the real collision.
    public class LevelTests
    {
        GameObject root;

        void Build(int index)
        {
            root = new GameObject("Level");
            Levels.Build(index, root.transform);
        }

        [TearDown]
        public void Clean()
        {
            if (root) Object.DestroyImmediate(root);
        }

        /// How far it is down to the floor from just above `feet`.
        static float Drop(Vector3 feet) => World.CastRay(feet + Vector3.up * 10, Vector3.down * 400, out var hit) ? hit.fraction * 400 - 10 : float.PositiveInfinity;

        static bool Fits(Vector3 feet) => World.PushOut(16, 72, feet + Vector3.up * 2, 0.1f).magnitude < 2;

        /// However you catch it: your eyes never jump, never end up in the skid, and your hands stay on the ends of your arms.
        [Test]
        public void The_helicopter_never_throws_you_about([Values(-180, 0, 180)] float across, [Values(-90, 60)] float up)
        {
            root = new GameObject("Level");
            var tom = Object.Instantiate(Kit.I.morrow, root.transform).transform;
            var scene = Getaway.Put(root.transform, tom, Vector3.zero);
            tom.gameObject.AddComponent<Actor>();
            scene.Come();
            scene.Move(6);
            var feet = scene.Bar + new Vector3(across, up - 66, -150);
            scene.Grab(feet, new Vector3(0, 200, 600), feet + Vector3.up * 64, Quaternion.Euler(-10, 25, 0));
            var wrong = "";
            var (was, at) = (scene.Eyes.Value, 0f);
            for (; scene.Now != Getaway.Part.Over && at < 20; at += 1 / 60f)
            {
                scene.Move(1 / 60f);
                var now = scene.Eyes.Value;
                var hanging = scene.Now == Getaway.Part.Hanging;
                if (Quaternion.Angle(was.turn, now.turn) > (hanging ? 8 : 14)) wrong += $"{at:0.00}: eyes turned {Quaternion.Angle(was.turn, now.turn):0} in one picture\n";
                if (hanging && scene.Time_ > 0.6f)
                {
                    if ((now.at - was.at).magnitude > 12) wrong += $"{at:0.00}: eyes moved {(now.at - was.at).magnitude:0.0} in one picture\n";
                    var off = Vector3.Cross(now.at - scene.Bar, scene.transform.GetChild(0).forward).magnitude;
                    if (off < 5) wrong += $"{at:0.00}: eyes {off:0.0} from the middle of the skid\n";
                    for (var i = 0; i < 2; i++) if (scene.Stretch(i) > 25.5f) wrong += $"{at:0.00}: arm {i} is {scene.Stretch(i):0.0} long\n";
                }
                was = now;
            }
            Assert.IsEmpty(wrong);
            Assert.That(at, Is.InRange(11, 13), "seconds it takes");
        }

        /// Whatever the Loyal Customer's doing, his hands stay on the ends of his arms and nothing about him jumps.
        [Test]
        public void The_loyal_customer_holds_together([Values] Customer.Part part, [Values] Customer.Move move)
        {
            if (part != Customer.Part.Fighting && move != 0) Assert.Ignore("only does that in a fight");
            root = new GameObject("Level");
            new GameObject("Town").transform.SetParent(root.transform);
            var him = Customer.Begin(root.transform);
            var wrong = "";
            var was = him.Sword;
            him.Try(part, move);
            for (var at = 0f; at < 4; at += 1 / 60f)
            {
                him.Try(1 / 60f);
                for (var i = 0; i < 2; i++) if (him.Stretch(i) > 1.04f) wrong += $"{at:0.00}: arm {i} is {him.Stretch(i):0.00} as long as it is\n";
                if ((him.Sword - was).magnitude > 24) wrong += $"{at:0.00}: the sword moved {(him.Sword - was).magnitude:0} in one picture\n";
                was = him.Sword;
            }
            Assert.IsEmpty(wrong);
        }

        /// They used to patter along at five to ten steps a second, and everything shook with it.
        [Test]
        public void Nobody_shuffles([Values(154, 280, 600, 1200)] float speed) => Assert.That(Actor.Cadence(speed), Is.InRange(1.8f, 3.8f));

        /// The game asks for sounds by name, so a missing one would only be noticed when it's wanted.
        [Test]
        public void Every_sound_a_reload_asks_for_is_there([Values("Revolver", "Shotgun", "Rifle", "Launcher", "Homobonus")] string gun)
        {
            foreach (var blow in Held.Blows(gun))
                Assert.IsTrue(System.Array.Exists(Kit.I.sounds, s => s.name.TrimEnd('1', '2', '3', '4') == gun + blow.sound), gun + blow.sound);
        }

        [Test]
        public void Every_level_has_a_calm_and_a_fight_tune_that_stay_in_step([NUnit.Framework.Range(0, 7)] int index)
        {
            AudioClip Find(string part) => System.Array.Find(Kit.I.music, m => m.name == Music.Sets[index] + part);
            Assert.IsNotNull(System.Array.Find(Kit.I.sounds, s => s.name == Levels.All[index].air));
            Assert.IsNotNull(Find("Calm"));
            Assert.AreEqual(Find("Calm").samples, Find("Fight").samples);
            Assert.AreEqual(Find("Calm").samples, Find("FightFuzz").samples);
        }

        [Test]
        public void Everyone_stands_on_something_with_room_round_them([NUnit.Framework.Range(0, 7)] int index)
        {
            Build(index);
            var level = Levels.All[index];
            Assert.Less(Mathf.Abs(Drop(level.spawn)), 3, "start");
            Assert.IsTrue(Fits(level.spawn), "start");
            var wrong = "";
            for (var i = 0; i < level.hunters.Length; i++)
            {
                if (Mathf.Abs(Drop(level.hunters[i])) >= 3) wrong += $"hunter {i} at {level.hunters[i]} is {Drop(level.hunters[i]):0} off the ground\n";
                if (!Fits(level.hunters[i])) wrong += $"hunter {i} at {level.hunters[i]} is stuck in something\n";
            }
            Assert.IsEmpty(wrong);
            foreach (var dummy in level.dummies) Assert.Less(Mathf.Abs(Drop(dummy)), 3, "dummy");
            if (level.exit is { } exit) Assert.Less(Mathf.Abs(Drop(exit)), 12, "exit");
            foreach (var (gun, at) in level.guns)
            {
                Assert.Less(Mathf.Abs(Drop(at)), 3, gun.ToString());
                Assert.IsTrue(Fits(at), $"the {gun} is stuck in something");
                Assert.IsNotNull(Kit.I.Prop("Found" + gun));
            }
            foreach (var (odd, at) in level.secrets)
            {
                Assert.Less(Mathf.Abs(Drop(at)), 3, odd);
                Assert.IsTrue(Fits(at), $"the {odd} is stuck in something");
            }
            foreach (var at in level.hearts)
            {
                Assert.Less(Mathf.Abs(Drop(at)), 3, $"heart at {at}");
                Assert.IsTrue(Fits(at), $"the heart at {at} is stuck in something");
            }
        }

        /// They come for you on foot, and the way out can be walked to. The roofs are the exception: up there you jump.
        [Test]
        public void Everybody_can_walk_to_you_and_you_to_the_way_out([Values(0, 1, 2, 3, 4, 7)] int index)
        {
            Build(index);
            var clock = System.Diagnostics.Stopwatch.StartNew();
            Routes.Lay(root.transform);
            Debug.Log($"ROUTES {Levels.All[index].name}: {clock.ElapsedMilliseconds} ms");
            var level = Levels.All[index];
            var path = new UnityEngine.AI.NavMeshPath();
            var lost = "";
            void Walk(Vector3 from, Vector3 to, string who)
            {
                // A long way is worked out a stretch at a time, as it is when they walk it.
                var end = from;
                var found = false;
                for (var i = 0; i < 4 && Routes.Find(end, to, path); i++)
                {
                    found = true;
                    var gone = Vector3.Distance(end, path.corners[^1]);
                    end = path.corners[^1];
                    if (gone < 100) break;
                }
                if (!found || Movement.Flat(end - to).magnitude > 60 || Mathf.Abs(end.y - to.y) > 60) lost += $"{who} from {from} gets to {end}\n";
            }
            for (var i = 0; i < level.hunters.Length; i++) Walk(level.hunters[i], level.spawn, $"hunter {i}");
            if (level.exit is { } exit) Walk(level.spawn, exit, "you");
            foreach (var (gun, at) in level.guns) Walk(level.spawn, at, $"you, to the {gun},");
            foreach (var (odd, at) in level.secrets) Walk(level.spawn, at, $"you, to the hidden {odd},");
            foreach (var at in level.hearts) if (index != Levels.Hospital || at.y < 300) Walk(level.spawn, at, "you, to the heart,"); // over the front doors you jump
            foreach (var plan in level.locks) Walk(level.spawn, plan.at, $"you, to {plan.Name},");
            Assert.IsEmpty(lost);
        }

        /// Behind the bookcase, once it's out of the way.
        [Test]
        public void You_can_walk_from_his_office_to_his_bedside_drawer()
        {
            Build(6);
            Routes.Lay(root.transform);
            var (_, drawer) = System.Array.Find(Levels.All[6].secrets, s => s.odd == "Homobonus");
            var path = new UnityEngine.AI.NavMeshPath();
            Assert.IsTrue(Routes.Find(Levels.All[6].stops[^2], drawer, path));
            Assert.Less(Movement.Flat(path.corners[^1] - drawer).magnitude, 60);
        }

        /// Come back at any of them and you've something to stand on and a way on from it.
        [Test]
        public void Every_checkpoint_is_somewhere_you_can_carry_on_from([Values(1, 2, 3, 4, 5, 6, 7)] int index)
        {
            Build(index);
            Routes.Lay(root.transform);
            var level = Levels.All[index];
            var path = new UnityEngine.AI.NavMeshPath();
            var tuning = ScriptableObject.CreateInstance<MovementTuning>();
            var wrong = "";
            var before = level.spawn.z;
            Assert.GreaterOrEqual(level.stops.Length, 9);
            void Check(Vector3 at, string what)
            {
                var state = MovementState.At(at);
                for (var i = 0; i < 60; i++) state = Movement.Step(state, default, tuning, 1f / 60);
                if (!state.onGround || Vector3.Distance(state.position, at) > 5 || !Fits(at)) wrong += $"{what} at {at} leaves you at {state.position}\n";
                // On to the way out, or in the city to the end of whichever part of it you're in.
                var goal = level.tower ? LiftFrom(at) : !level.city ? level.exit.Value : City.Where(at) switch
                {
                    City.Place.Town or City.Place.Platform => LevelBuilder.V(-500, Levels.Metro, -11300), City.Place.Office => level.exit.Value, _ => at,
                };
                var end = at;
                for (var i = 0; i < 9 && Routes.Find(end, goal, path); i++)
                {
                    var gone = Vector3.Distance(end, path.corners[^1]);
                    end = path.corners[^1];
                    if (gone < 100) break;
                }
                if (Movement.Flat(end - goal).magnitude > 70 || Mathf.Abs(end.y - goal.y) > 70) wrong += $"{what} at {at} only gets you to {end}\n";
            }
            for (var i = 0; i < level.stops.Length; i++)
            {
                var at = level.stops[i];
                Check(at, $"checkpoint {i}");
                if (level.errand == null && at.z <= before) wrong += $"checkpoint {i} at {at} is no further than the one before\n";
                before = at.z;
            }
            foreach (var at in level.rockets) Check(at, "a crate of rockets");
            Assert.IsEmpty(wrong);
        }

        [Test]
        public void Rockets_run_out_and_nothing_else_does()
        {
            int Shots(Gun gun)
            {
                var shots = 0;
                for (var i = 0; i < 400; i++) if (gun.Tick(true, false, 1, 0.1f, 0.2f, 0.05f).fired) shots++;
                return shots;
            }
            var tube = new Gun { loaded = 1, spare = 3 };
            Assert.AreEqual(4, Shots(tube));
            Assert.AreEqual(0, tube.loaded + tube.spare);
            Assert.IsFalse(tube.Reloading, "reloading with nothing");
            tube.spare = 2;
            Assert.AreEqual(2, Shots(tube), "after finding a crate");
            Assert.Greater(Shots(new Gun()), 40);

            var city = System.Array.FindIndex(Levels.All, l => l.city);
            Assert.AreEqual(0, new Weapons(city).Rockets, "you haven't got the launcher yet");
            Assert.AreEqual(Gun.Endless, new Weapons(Levels.Training).Rockets);
            var mine = new Weapons(city);
            Assert.IsTrue(mine.Restock(100));
            Assert.AreEqual(Weapons.MostRockets, mine.Rockets);
            Assert.IsFalse(mine.Restock(1), "carrying more than you can");
            Assert.AreEqual(Weapons.MostRockets, new Weapons(mine.Keep()).Rockets, "lost at a checkpoint");
        }

        [Test]
        public void You_can_reload_with_rounds_left_even_right_after_a_shot()
        {
            var gun = new Gun();
            Assert.IsTrue(gun.Tick(true, false, 6, 0.3f, 1, 0.01f).fired);
            Assert.IsFalse(gun.Tick(true, true, 6, 0.3f, 1, 0.01f).fired);
            Assert.IsTrue(gun.Reloading, "the press was lost");
            Assert.AreEqual(5, gun.loaded);
            for (var i = 0; i < 110; i++) gun.Tick(false, false, 6, 0.3f, 1, 0.01f);
            Assert.AreEqual(6, gun.loaded);
            gun.Tick(false, true, 6, 0.3f, 1, 0.01f);
            Assert.IsFalse(gun.Reloading, "it's full");
        }

        [Test]
        public void A_shield_can_be_shot_out_of_their_hand()
        {
            var piece = Kit.I.hunters[14].transform.Find("Shield");
            Assert.IsTrue(piece && piece.GetComponent<SkinnedMeshRenderer>(), "it's part of them");
            Assert.Less(Hunter.ShieldHealth / Kit.I.weapons.revolver.damage, 6, "one cylinder should do it");
        }

        [Test]
        public void Every_setting_is_kept_under_a_name_of_its_own_and_can_be_changed()
        {
            var seen = new System.Collections.Generic.HashSet<string>();
            foreach (var (_, all) in Settings.Pages)
                foreach (var one in all)
                {
                    Assert.IsTrue(seen.Add(one.key), one.key);
                    float was = one.Value, along = one.Along;
                    one.Turn(along < 1 ? 1 : -1);
                    Assert.AreNotEqual(was, one.Value, one.key);
                    one.Value = was;
                    Assert.AreEqual(was, one.Value, 1e-4f, one.key);
                    Assert.IsNotEmpty(one.Says);
                }
        }

        [Test]
        public void Everybody_given_a_look_has_a_model()
        {
            foreach (var level in Levels.All)
            {
                if (level.looks == null) continue;
                Assert.AreEqual(level.hunters.Length, level.looks.Length, level.name);
                foreach (var look in level.looks) Assert.IsTrue(look < Kit.I.hunters.Length && Kit.I.hunters[look], $"{level.name} look {look}");
            }
        }

        [Test]
        public void Nobody_wanders_into_somebody_elses_level()
        {
            foreach (var look in Levels.All[Levels.Forest].looks) Assert.GreaterOrEqual(look, 8, "only the staff were invited to the forest");
            foreach (var level in Levels.All[1..]) Assert.IsNotNull(level.looks, $"{level.name} has everybody in it");
        }

        /// A fair fight: at no heart rate does one stab drop someone who's stabbing back.
        [Test]
        public void One_stab_is_never_enough()
        {
            foreach (var tier in Kit.I.heart.tiers) Assert.Less(Kit.I.weapons.knife.damage * tier.damage, Hunter.Full / 1.5f, tier.name);
            foreach (var tier in Kit.I.heart.tiers) Assert.Less(Kit.I.weapons.complaint.damage * tier.damage, Hunter.Full, $"{tier.name}, with a saw");
            // It takes longer than it takes to be shot.
            var chain = Kit.I.weapons.chain;
            Assert.That(Hunter.Full / chain.damage * chain.interval, Is.InRange(0.7f, 1.3f), "seconds of sawing");
        }

        /// The odd ones: hidden, one of a kind, and only swapped in when you say so.
        [Test]
        public void An_odd_weapon_stands_in_only_once_found_and_only_when_picked()
        {
            // The saw isn't in the list: it's what the Loyal Customer drops.
            CollectionAssert.AreEquivalent(Odd.All.Select(o => o.name), Levels.All.SelectMany(level => level.secrets).Select(s => s.odd).Append("Complaint"));
            int found = PlayerPrefs.GetInt("OddFound"), used = PlayerPrefs.GetInt("OddUsed");
            var had = Odd.All.Select(o => o.kind).Distinct().ToDictionary(kind => kind, Odd.Used);
            try
            {
                foreach (var (odd, gun) in Odd.All)
                {
                    Odd.Use(gun, null);
                    string usual = Weapons.Model(gun, new Upgrades()), name = Weapons.Name(gun);
                    if (!Odd.Found(odd))
                    {
                        Odd.Use(gun, odd);
                        Assert.IsNull(Odd.Used(gun), $"swapped to a {odd} nobody's found");
                    }
                    Odd.Find(odd);
                    Assert.AreEqual(odd, Odd.Used(gun));
                    Assert.AreEqual(odd, Weapons.Model(gun, new Upgrades()));
                    Assert.AreNotEqual(name, Weapons.Name(gun));
                    Assert.IsTrue(System.Array.Exists(Kit.I.held, h => h.name == odd), $"nothing to hold for the {odd}");
                    Assert.IsNotNull(Kit.I.Prop("Found" + odd));
                    Odd.Use(gun, null);
                    Assert.AreEqual(usual, Weapons.Model(gun, new Upgrades()));
                    Assert.IsTrue(Odd.Found(odd), "putting it away lost it");
                }
                // Swapping goes through every one you've found, and back to the usual one.
                var seen = new System.Collections.Generic.List<string>();
                for (var k = 0; k < 3; k++)
                {
                    seen.Add(Odd.Next(WeaponKind.Shotgun));
                    Odd.Use(WeaponKind.Shotgun, seen[^1]);
                }
                CollectionAssert.AreEqual(new[] { "Harpoon", "FlareGun", null }, seen);
            }
            finally
            {
                foreach (var (gun, odd) in had) Odd.Use(gun, odd);
                PlayerPrefs.SetInt("OddFound", found);
                PlayerPrefs.SetInt("OddUsed", used);
            }
        }

        [Test]
        public void Guns_are_yours_from_the_level_after_you_find_them()
        {
            for (var gun = WeaponKind.Revolver; gun <= WeaponKind.Launcher; gun++)
            {
                Assert.IsFalse(Levels.Carried(gun, 1), $"you start with the {gun}");
                Assert.IsTrue(Levels.Carried(gun, Levels.Training), $"training has no {gun}");
                var where = System.Array.FindIndex(Levels.All, level => System.Array.Exists(level.guns, g => g.gun == gun));
                Assert.Greater(where, 0, $"the {gun} is nowhere");
                for (var i = 1; i < Levels.All.Length; i++) Assert.AreEqual(i > where, Levels.Carried(gun, i), $"{gun} in level {i}");
            }
            Assert.IsTrue(Levels.Carried(WeaponKind.Knife, 1));
            Assert.IsFalse(new Upgrades().Offers(Perk.None, 3).Exists(o => o.weapon == WeaponKind.Launcher), "offered an upgrade for a gun you haven't found");
        }

        [Test]
        public void Everybody_can_bend_and_stands_six_feet_tall([NUnit.Framework.Range(0, 30)] int who)
        {
            root = Object.Instantiate(who < Kit.I.hunters.Length ? Kit.I.hunters[who] : who == Kit.I.hunters.Length ? Kit.I.morrow : Kit.I.zombie);
            var skin = root.GetComponentInChildren<SkinnedMeshRenderer>();
            Assert.IsTrue(skin, "no skin");
            foreach (var bone in new[] { "Hips", "Chest", "Head", "ThighL", "FootR" }) Assert.IsTrue(System.Array.Exists(skin.bones, b => b.name == bone), bone);
            Assert.IsTrue(who is 5 or >= 15 and < 18 or >= 21 and < 24 or 25 or > 28 || System.Array.Exists(skin.sharedMaterials, m => m.name.Contains("glow_muzzle")), "nothing glows before a shot");
            // The renderer's own bounds are padded, so measure the mesh.
            var mesh = new Mesh();
            skin.BakeMesh(mesh, true);
            float low = float.PositiveInfinity, high = float.NegativeInfinity;
            foreach (var v in mesh.vertices)
            {
                var y = skin.transform.TransformPoint(v).y;
                (low, high) = (Mathf.Min(low, y), Mathf.Max(high, y));
            }
            Assert.That(low, Is.InRange(-3, 3), "feet");
            Assert.That(high, Is.InRange(60, who is 16 or 17 ? 90 : 85), "top of the head"); // those two have their hands up
        }

        /// A model that kept the material from its own file looks nearly right, only half shiny all over, like plastic.
        [Test]
        public void Every_model_wears_its_own_shine()
        {
            var models = new System.Collections.Generic.List<GameObject> { Kit.I.morrow, Kit.I.zombie, Kit.I.dummy, Kit.I.gibs, Kit.I.rocket, Kit.I.bits };
            models.AddRange(Kit.I.hunters);
            models.AddRange(Kit.I.props);
            models.AddRange(System.Array.ConvertAll(Kit.I.held, h => h.model));
            foreach (var model in models)
                foreach (var look in model.GetComponentsInChildren<Renderer>(true))
                    foreach (var paint in look.sharedMaterials)
                    {
                        Assert.IsTrue(paint, $"{model.name}: no material");
                        if (paint.name.Contains("glow_") || paint.shader.name != "Universal Render Pipeline/Lit" || paint.IsKeywordEnabled("_ALPHATEST_ON")) continue;
                        Assert.IsTrue(paint.GetTexture("_MetallicGlossMap") && paint.IsKeywordEnabled("_METALLICSPECGLOSSMAP"), $"{model.name}: {paint.name} has no shine map");
                    }
        }

        /// The poses are written by Blender and the pieces are named there, so the two can drift apart.
        [Test]
        public void Every_weapon_has_the_pieces_its_poses_move()
        {
            foreach (var name in new[] { "Knife", "KnifeGrand", "Revolver", "Shotgun", "ShotgunQuad", "Rifle", "RifleBig", "Launcher", "LauncherQuad", "Heart" })
            {
                var held = System.Array.Find(Kit.I.held, h => h.name == name);
                Assert.IsNotNull(held, name);
                var parts = System.Array.ConvertAll(held.model.GetComponentsInChildren<Renderer>(), r => r.name);
                foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(held.poses.text, "\"name\": \"(.*?)\"")) CollectionAssert.Contains(parts, m.Groups[1].Value, name);
                if (name == "Heart") Assert.AreEqual(2, System.Array.FindAll(held.model.GetComponentsInChildren<SkinnedMeshRenderer>(), s => s.sharedMesh.blendShapeCount > 0).Length, "the heart and hand can't be squeezed");
            }
        }

        [Test]
        public void The_player_settles_at_every_start([NUnit.Framework.Range(0, 7)] int index)
        {
            Build(index);
            var tuning = ScriptableObject.CreateInstance<MovementTuning>();
            var state = MovementState.At(Levels.All[index].spawn);
            for (var i = 0; i < 60; i++) state = Movement.Step(state, default, tuning, 1f / 60);
            Assert.IsTrue(state.onGround);
            Assert.Less(Vector3.Distance(state.position, Levels.All[index].spawn), 5);
        }

        /// The city comes in pieces, and you're carried between two of them: each has to be walkable by itself.
        [Test]
        public void The_city_can_be_walked_from_the_ship_to_the_train_and_from_the_wreck_to_the_doors()
        {
            var city = System.Array.FindIndex(Levels.All, l => l.city);
            Build(city);
            var clock = System.Diagnostics.Stopwatch.StartNew();
            Routes.Lay(root.transform);
            Debug.Log($"ROUTES {Levels.All[city].name}: {clock.ElapsedMilliseconds} ms");
            var level = Levels.All[city];
            var wreck = LevelBuilder.V(30, Levels.OfficeFloor + 1, Levels.Buffers - 210);
            var lost = "";
            var path = new UnityEngine.AI.NavMeshPath();
            void Walk(Vector3 from, Vector3 to, string who)
            {
                var end = from;
                for (var i = 0; i < 9 && Routes.Find(end, to, path); i++)
                {
                    var gone = Vector3.Distance(end, path.corners[^1]);
                    end = path.corners[^1];
                    if (gone < 100) break;
                }
                if (Movement.Flat(end - to).magnitude > 70 || Mathf.Abs(end.y - to.y) > 70) lost += $"{who} from {from} gets to {end}, not {to}\n";
            }
            Vector3 platform = LevelBuilder.V(-500, Levels.Metro, -11300), back = Levels.Aboard(0, 0, 0, -280);
            Walk(level.spawn, level.guns[0].at, "you, to the launcher,");
            Walk(level.spawn, level.hearts[0], "you, to the cold store,");
            Walk(level.spawn, Customer.Kneels, "you, to the counter,");
            Walk(level.spawn, platform, "you, to the platform,");
            Walk(platform, back, "you, aboard,");
            Walk(back, Levels.Aboard(2, 0, 0, 160), "you, to the post,");
            Walk(Levels.Aboard(4, 0, 0, -260), Levels.Aboard(5, 0, 0, 40), "you, to the cab,");
            Walk(wreck, level.exit.Value, "you, to the staff lift,");
            Walk(level.spawn, City.Sealed, "you, to the tower,");
            Walk(City.Sealed, level.guns[0].at, "you, to the police station,");
            Walk(level.guns[0].at, City.Needs[0].at, "you, to the pawnbroker's,");
            Walk(City.Needs[0].at, City.Needs[0].gate, "you, to the gate,");
            for (var i = 0; i < level.hunters.Length; i++)
            {
                var at = level.hunters[i];
                var goal = City.Where(at) switch { City.Place.Town when at.y < 400 => level.spawn, // nobody jumps off a roof
                     City.Place.Platform => platform, City.Place.Office => wreck, City.Place.Train when at.y < Levels.Metro + 100 => Levels.Aboard(City.Where(at) == City.Place.Train && -at.z < Levels.Tail - 4 * Levels.Pitch ? 4 : 0, 0, 0, 0), _ => at };
                Walk(at, goal, $"number {i}, a {level.looks[i]},");
            }
            Assert.IsEmpty(lost);
        }

        /// What the city asks for by name while it runs.
        [Test]
        public void The_city_has_everything_it_needs()
        {
            foreach (var prop in new[] { "Tower", "Tunnel", "LowSignal", "Armoured", "ArmouredDead", "Barrier", "Customer", "ComplaintHis", "FoundComplaint", "PhoneBase", "Chairman", "Hatch", "Vigil", "ShopPawnOpen", "PoliceFront", "ArcadeRoof", "ArcadeClock", "CellBars", "Bill", "LiftLeaf", "ReaderHand" }) Assert.IsNotNull(Kit.I.Prop(prop));
            foreach (var sound in new[] { "Train", "Brakes", "Chime", "Dial", "SawIdle", "SawRun", "SawStart", "SawStall" }) Assert.IsTrue(System.Array.Exists(Kit.I.sounds, s => s.name.TrimEnd('1', '2', '3', '4') == sound), sound);
            Assert.IsTrue(Kit.I.paper);
            // The tunnel comes round again before you see the end of it.
            Assert.Greater(City.Rings * City.Length, 4800 + 3000);
            // Everybody has a place, and there's somebody in each.
            var level = System.Array.Find(Levels.All, l => l.city);
            foreach (City.Place place in System.Enum.GetValues(typeof(City.Place))) Assert.IsTrue(System.Array.Exists(level.hunters, at => City.Where(at) == place), place.ToString());
            var before = float.NegativeInfinity;
            foreach (var (z, words) in level.calls)
            {
                Assert.Greater(z, before, words);
                before = z;
            }
            Assert.LessOrEqual(level.stops.Length, 31, "they're kept as bits");
        }

        /// Until the doors shut there's no getting at what opens the old line; once they have, everything there is to read can be got
        /// near. And nobody who isn't about yet is anywhere but the town.
        [Test]
        public void The_city_opens_when_the_tower_shuts()
        {
            Build(5);
            var level = Levels.All[5];
            Assert.AreEqual(level.hunters.Length, City.Needs[0].first + City.Needs[0].ambush.Length);
            for (var i = City.Needs[0].first - Levels.OnDuty; i < level.hunters.Length; i++) Assert.AreEqual(City.Place.Town, City.Where(level.hunters[i]), $"{i} at {level.hunters[i]}");
            void Hang(Vector3 foot, Vector3 size)
            {
                var go = new GameObject("Blind") { layer = World.Layer };
                go.transform.SetParent(root.transform);
                go.transform.position = foot + Vector3.up * size.y / 2;
                go.AddComponent<BoxCollider>().size = size;
            }
            System.Collections.Generic.Dictionary<Vector3Int, int> Been()
            {
                Physics.SyncTransforms();
                var been = new System.Collections.Generic.Dictionary<Vector3Int, int>();
                Holes(new() { level.spawn }, new Portal[0], been);
                return been;
            }
            bool Near(System.Collections.Generic.Dictionary<Vector3Int, int> been, Vector3 at, float near) => been.Keys.Any(c => Vector3.Distance(new(c.x * Across, c.y * Up, c.z * Across), at) < near);
            Hang(City.Needs[0].gate, new(180, 140, 12));
            var open = Been();
            foreach (var clue in City.Words) if (clue.at.y > 0) Assert.IsTrue(Near(open, clue.at + Vector3.down * 60, 110), clue.title);
            Assert.IsTrue(Near(open, level.guns[0].at, 60) && Near(open, City.Needs[0].at, 60) && Near(open, City.Sealed, 120));
            Hang(LevelBuilder.V(Levels.FromStreet, 0, Levels.Shut - 8), new(250, 200, 12));
            Hang(LevelBuilder.V(Levels.FromSquare, 0, Levels.Front + 8), new(250, 200, 12));
            Hang(Levels.Pawn + Vector3.right * 6, new(12, 108, 84));
            var shut = Been();
            Assert.IsTrue(Near(shut, City.Sealed, 120), "no getting to the tower");
            Assert.IsFalse(Near(shut, level.guns[0].at, 60) || Near(shut, City.Needs[0].at, 60), "round the blinds");
        }

        /// Up to the wards, down the chute and back up into the hall: what's shut, each time, is the other ways of doing it. And
        /// everything there is to read can be got near.
        [Test]
        public void The_hospital_only_goes_round_one_way()
        {
            Build(Levels.Hospital);
            var level = Levels.All[Levels.Hospital];
            Assert.AreEqual(level.hunters.Length, Hospital.Needs[0].first + Hospital.Needs[0].ambush.Length);
            Assert.AreEqual(Infirmary.Staff.Count, Hospital.Needs[0].first);
            var gate = Put(Infirmary.Gate, 0, new(150, 140, 12));
            var blinds = Hospital.Blinds.Select(b => Put(b.foot, b.yaw, new(b.wide, b.high, 12))).ToArray();
            System.Func<Vector3, float, bool> Been(Vector3 from, params int[] shut)
            {
                for (var i = 0; i < blinds.Length; i++) blinds[i].SetActive(shut.Contains(i));
                Physics.SyncTransforms();
                var been = new System.Collections.Generic.Dictionary<Vector3Int, int>();
                Holes(new() { from }, new Portal[0], been);
                return (at, near) => been.Keys.Any(c => Vector3.Distance(new(c.x * Across, c.y * Up, c.z * Across), at) < near);
            }
            var laundry = level.stops[6];
            var near = Been(level.spawn, 3, 4);
            Assert.IsTrue(near(Hospital.Things, 60) && near(Infirmary.Nine + Vector3.forward * -90, 80), "no way to your things, or to him");
            Assert.IsFalse(near(laundry, 200) || near(Hospital.Label, 120), "down there without his eye");
            foreach (var heart in level.hearts) if (heart.y > -60) Assert.IsTrue(near(heart, 60), $"no way to the heart at {heart}");
            foreach (var clue in Hospital.Reads) if (clue.at.y > 0 && clue.title != "LINEN") Assert.IsTrue(near(clue.at + Vector3.down * 60, 115), clue.title);
            near = Been(Hospital.Needs[0].at, 2);
            Assert.IsTrue(near(Infirmary.Chute, 60), "no way to the chute");
            Assert.IsTrue(near(laundry, 60), "no way down it");
            Assert.IsTrue(near(Infirmary.Gate + Vector3.back * 60, 60), "no way along to the gate");
            gate.SetActive(false);
            near = Been(level.stops[6], 0, 1);
            Assert.IsTrue(near(Hospital.Label, 120) && near(level.stops[10], 60), "no way to the label, or from it to the scanner");
            Assert.IsFalse(near(level.exit.Value, 200), "out past the front doors while they're shut");
        }

        /// Past the end of a corridor that's a dead end to look at; and what's in there can be glimpsed on the way by, and only as
        /// far as there's a corridor for it to be in.
        [Test]
        public void The_wall_at_the_end_of_the_chapel_corridor_is_only_paint()
        {
            Build(Levels.Hospital);
            var before = LevelBuilder.V(Penitent.End + 60, Infirmary.Up, Penitent.Mouth);
            var been = new System.Collections.Generic.Dictionary<Vector3Int, int>();
            Holes(new() { before }, new Portal[0], been);
            Assert.IsTrue(been.Keys.Any(c => Vector3.Distance(new(c.x * Across, c.y * Up, c.z * Across), Penitent.Stands) < 60), "it's a real wall");
            Assert.IsTrue(Penitent.Inside(Penitent.Stands) && !Penitent.Inside(before));
            Assert.IsTrue(root.GetComponentsInChildren<Renderer>().Any(r => r.bounds.Contains(before + new Vector3(-64, 60, 0))), "there's no wall to see");
            var eye = Vector3.up * 64;
            Assert.IsTrue(World.Clear(LevelBuilder.V(-580, Infirmary.Up, -290) + eye, LevelBuilder.V(-765, Infirmary.Up, Penitent.Mouth - 42) + eye), "nothing to see from the gallery");
            Assert.IsTrue(World.Clear(LevelBuilder.V(-580, Infirmary.Up, Penitent.Mouth) + eye, LevelBuilder.V(-1180, Infirmary.Up, Penitent.Mouth) + eye), "or from in front of it");
            Assert.IsNotNull(Kit.I.Picture("Angel"));
            foreach (var name in new[] { "Mask", "AngelClose" }) Assert.IsTrue(Kit.I.art.Any(a => a.name == name), name);
        }

        /// Where you stop for breath on the way there, your hand's on something.
        [Test]
        public void There_is_something_to_lean_on_in_the_rubble()
        {
            Build(Levels.Hospital);
            foreach (var name in new[] { "Dangling", "Ambulance", "Gurney", "Seymour", "SeymourTakes", "SisterPush", "FoundHeart" }) Assert.IsNotNull(Kit.I.Prop(name));
            var post = Admission.Post;
            Assert.IsTrue(root.GetComponentsInChildren<Renderer>().Any(r => r.bounds.Contains(post) || Vector3.Distance(r.bounds.ClosestPoint(post), post) < 9), "nothing to hold on to");
        }

        [Test]
        public void A_low_signal_only_misses_you_if_you_slide_or_stand_aside()
        {
            const float roof = 165, low = roof + 38;
            Assert.IsTrue(City.Struck(roof, false, 0, low));
            Assert.IsFalse(City.Struck(roof, true, 0, low));
            Assert.IsTrue(City.Struck(roof + 60, false, 0, low), "jumped into it");
            Assert.IsTrue(City.Struck(roof + 60, true, 0, low), "slid through the air into it");
            Assert.IsFalse(City.Struck(roof, false, 290, low), "it's over the other train too");
        }

        [Test]
        public void A_shield_stops_what_comes_at_its_front()
        {
            Assert.IsTrue(Hunter.Blocks(Vector3.back, Vector3.forward));
            Assert.IsTrue(Hunter.Blocks(Vector3.back, new Vector3(0.8f, -0.4f, 1)), "from above, a bit to one side");
            Assert.IsFalse(Hunter.Blocks(Vector3.back, Vector3.right), "from the side");
            Assert.IsFalse(Hunter.Blocks(Vector3.back, Vector3.back), "from behind");
        }

        /// Where whoever's at a place in the tower is trying to get to. The folding floor's in pieces that only join up as you walk
        /// it, and there's nowhere to walk to off the roof.
        static Vector3 LiftFrom(Vector3 at)
        {
            var floor = System.Array.FindLast(Levels.Floors, f => at.z > f.along - 200);
            return floor.kind == typeof(Folding) || floor.kind == typeof(Office) || floor.kind == typeof(TopFloor) ? at : LevelBuilder.V(0, 1, floor.end + 60) + Vector3.forward * floor.along;
        }

        [Test]
        public void The_tower_has_everything_it_needs()
        {
            foreach (var prop in new[] { "LiftLeaf", "LiftFrame", "LiftCab", "GiantBody", "GiantHead", "GiantUpper", "GiantFore", "GiantHand", "Walrus", "Pelican", "Ox", "Chopper", "Rotor", "Dangling" }) Assert.IsNotNull(Kit.I.Prop(prop));
            foreach (var sound in new[] { "Muzak", "Blades" }) Assert.IsTrue(System.Array.Exists(Kit.I.sounds, s => s.name == sound), sound);
            Assert.IsTrue(Kit.I.thrasher && Kit.I.portal);
            var before = float.NegativeInfinity;
            foreach (var floor in Levels.Floors)
            {
                Assert.Greater(floor.along, before, floor.name);
                Assert.IsTrue(floor.music == "" || System.Array.Exists(Kit.I.music, m => m.name == floor.music + "Calm"), floor.name);
                before = floor.along - floor.end;
            }
        }

        /// The floors that come in pieces: each piece can be walked from where you come into it to where it lets you out. `x, y, z`
        /// are as the floor's drawn.
        [Test]
        public void Every_piece_of_the_tower_lets_you_out_the_other_side()
        {
            Build(System.Array.FindIndex(Levels.All, l => l.tower));
            Routes.Lay(root.transform);
            var path = new UnityEngine.AI.NavMeshPath();
            var lost = "";
            void Walk(System.Type kind, string what, Vector3 from, Vector3 to)
            {
                var along = Vector3.forward * System.Array.Find(Levels.Floors, f => f.kind == kind).along;
                var end = from + along;
                for (var i = 0; i < 9 && Routes.Find(end, to + along, path); i++)
                {
                    var gone = Vector3.Distance(end, path.corners[^1]);
                    end = path.corners[^1];
                    if (gone < 100) break;
                }
                if (Vector3.Distance(end, to + along) > 60) lost += $"{what}: from {from} you get to {end - along}, not {to}\n";
            }
            Vector3 V(float x, float y, float z) => LevelBuilder.V(x, y, z);
            for (var i = 0; i < 5; i++)
            {
                var o = Vector3.right * Levels.OfficeApart * i;
                foreach (var (x, z) in new[] { (836, -170), (1056, -390), (836, -610) }) Walk(typeof(Office), $"office {i}", o + V(0, 0, -200), o + V(x, 0, z));
            }
            Walk(typeof(Office), "the open office", V(0, 0, -940), V(0, 0, -2620));
            Walk(typeof(TopFloor), "the penthouse", V(0, 0, -60), V(0, 0, -2100));
            Walk(typeof(Folding), "the long corridor", V(0, 0, -60), V(0, 0, -2290));
            Walk(typeof(Folding), "the wrung one", V(0, 0, -2740), V(0, 0, -3530));
            for (var i = 0; i < 4; i++) Walk(typeof(Folding), $"open plan {i}", V(Levels.OpenApart * i + (i == 2 ? 0 : 60), 0, -3640), V(Levels.OpenApart * 2 * (i == 2 ? 1 : 0) + (i == 2 ? 0 : Levels.OpenApart * i + 60), 0, -5030));
            Walk(typeof(Folding), "under the bridge", V(0, -340, -5520), V(45, 0, -6900)); // from there it's a jump
            Walk(typeof(Folding), "the far end of the bridge", V(0, 0, -7300), V(-250, 0, -7860));
            Walk(typeof(Folding), "the small office", V(0, 0, -8860), V(0, 0, -9410));
            Walk(typeof(Folding), "the big office", V(0, 0, -9760), V(0, 0, -12960));
            foreach (var (i, x, z) in new[] { (0, 130, -13430), (1, -250, -13050), (2, 250, -13310) }) Walk(typeof(Folding), $"waiting room {i}", V(0, 1600 * i, -12960), V(x, 1600 * i, z));
            Walk(typeof(Folding), "the last corridor", V(0, 0, -13660), V(0, 0, -14560));
            Assert.IsEmpty(lost);
        }

        /// Over the gaps in the bridge with the real movement, and off the end of it to the stairs.
        [Test]
        public void The_bridge_can_be_run_and_jumped()
        {
            Build(System.Array.FindIndex(Levels.All, l => l.tower));
            var along = Vector3.forward * System.Array.Find(Levels.Floors, f => f.kind == typeof(Folding)).along;
            var state = MovementState.At(LevelBuilder.V(0, 1, -5360) + along);
            foreach (var goal in new[] { LevelBuilder.V(45, 0, -5700), LevelBuilder.V(45, 0, -7400), LevelBuilder.V(0, 0, -7560), LevelBuilder.V(0, 0, -7700), LevelBuilder.V(-250, 0, -7700), LevelBuilder.V(-250, 0, -7860) })
            {
                var to = goal + along;
                for (var i = 0; i < 900 && Movement.Flat(to - state.position).magnitude > 20; i++)
                {
                    var way = Movement.Flat(to - state.position).normalized;
                    var edge = state.onGround && Drop(state.position + way * 14) > 60;
                    state = Movement.Step(state, new MoveInput { wish = Vector2.up, yaw = Mathf.Atan2(way.x, way.z), jump = edge }, Kit.I.movement, 1f / 60);
                }
                Assert.Less(Movement.Flat(to - state.position).magnitude, 20, $"stuck at {state.position - along} on the way to {goal}");
                Assert.Less(Mathf.Abs(state.position.y), 130, $"fell off on the way to {goal}");
            }
        }

        /// Fills each level the way you could get about it, jumping as high as you can and as far as you like, and looks for
        /// anywhere there's nothing under you, for ever.
        [Test]
        public void There_is_nowhere_to_fall_out_of_the_world([NUnit.Framework.Range(1, 7)] int index)
        {
            Build(index);
            var level = Levels.All[index];
            var starts = new System.Collections.Generic.List<Vector3>(level.stops) { level.spawn };
            starts.AddRange(level.hunters);
            if (level.tower)
                foreach (var floor in Levels.Floors)
                    if (floor != Levels.Floors[^1])
                    {
                        // The far doors of the lift you leave by, which never open.
                        var shut = new GameObject("Shut") { layer = World.Layer };
                        shut.transform.SetParent(root.transform);
                        shut.transform.position = LevelBuilder.V(0, 57, floor.end - Tower.Deep - 8) + Vector3.forward * floor.along;
                        shut.AddComponent<BoxCollider>().size = new(96, 114, 5);
                    }
            Physics.SyncTransforms();
            if (level.tower) root.AddComponent<Folding>().Join();
            // The offices' are joined up as you go; the rest lead somewhere or they're only a hole in a wall.
            var ways = root.GetComponentsInChildren<Portal>().Where(p => p.to || p.name.StartsWith("In") || p.name.StartsWith("Out")).ToArray();
            // You're put back if you fall on the line, or off the train; and the roof's edge is for jumping off.
            var holes = Holes(starts, ways).Where(h => !(level.city && City.Where(h.at) is not (City.Place.Town or City.Place.Office)) && !(level.tower && h.at.z > 47000));
            Assert.IsEmpty(string.Join("\n", holes.GroupBy(h => (Mathf.RoundToInt(h.at.x / 300), Mathf.RoundToInt(h.at.z / 300))).Select(g => g.OrderBy(h => h.at.y).First()).Take(60).Select(h => $"{h.at}, last stood at {h.stood}")));
        }

        /// With a gate shut you can get to what opens it, and jump as you may, to nothing past it.
        [Test]
        public void A_gate_keeps_you_from_what_is_past_it_and_not_from_its_key([Values(1, 2, 3, 4, 5, 7)] int index)
        {
            Build(index);
            var level = Levels.All[index];
            Assert.IsNotEmpty(level.locks);
            var wrong = "";
            var gates = level.locks.Select(plan =>
            {
                var shut = new GameObject("Gate") { layer = World.Layer };
                shut.transform.SetParent(root.transform);
                shut.transform.position = plan.gate + Vector3.up * plan.high / 2;
                shut.AddComponent<BoxCollider>().size = new(plan.wide, plan.high, 12);
                return shut;
            }).ToArray();
            if (index == 2) Put(Heights.Leaves.Where(l => l.opens));
            for (var i = 0; i < gates.Length; i++)
            {
                var plan = level.locks[i];
                Assert.IsTrue(Fits(plan.at) && Mathf.Abs(Drop(plan.at)) < 3, $"{plan.Name} is in something, or {Drop(plan.at)} up");
                Physics.SyncTransforms();
                var been = new System.Collections.Generic.Dictionary<Vector3Int, int>();
                Holes(new() { level.spawn }, new Portal[0], been);
                var places = been.Keys.Select(c => new Vector3(c.x * Across, c.y * Up, c.z * Across)).ToArray();
                if (!places.Any(p => Vector3.Distance(p, plan.at) < 60)) wrong += $"no way to {plan.Name}\n";
                // Beside the gate's wall there may be more deck to walk on. What counts is where you'd be going.
                var goals = level.stops.Append(level.exit.Value).Append(Woods.Road).Append(Freight.Points).Append(Hospital.Label).Concat(level.locks.Skip(i + 1).Select(next => next.at)).Where(at => index == 2 ? at == level.exit || (Mathf.Abs(at.x) < 1500 && at.z > plan.gate.z) : index == 1 ? at == Woods.Road && plan.wide > 0 : index == 3 ? at == Freight.Points && plan.wide > 0 : index == 7 ? at == Hospital.Label : at.z > plan.gate.z);
                foreach (var at in goals) if (places.Any(p => Vector3.Distance(p, at) < 60)) wrong += $"no need of {plan.Name} to get to {at}\n";
                gates[i].SetActive(false);
            }
            Assert.IsEmpty(wrong);
        }

        /// Shut, as far as walking into them goes.
        void Put(System.Collections.Generic.IEnumerable<Heights.Leaf> leaves)
        {
            foreach (var leaf in leaves) Put(leaf.at, leaf.across ? 0 : 90, new(leaf.wide, leaf.high, 12));
        }

        GameObject Put(Vector3 at, float yaw, Vector3 size)
        {
            var shut = new GameObject("Shut") { layer = World.Layer };
            shut.transform.SetParent(root.transform);
            shut.transform.SetPositionAndRotation(at + Vector3.up * size.y / 2, Quaternion.Euler(0, yaw, 0));
            shut.AddComponent<BoxCollider>().size = size;
            return shut;
        }

        /// What you're told about him is true of one house on the close and no other, and it's his.
        [Test]
        public void Only_one_house_on_the_close_is_his()
        {
            var fits = Heights.Plots.Where(p => Mathf.Abs(p.at.x) < 1500 && p.at.z > 4700).ToArray();
            Assert.AreEqual(5, fits.Length);
            System.Func<Heights.Plot, bool>[] told = { p => !p.Tall, p => p.car == 0, p => p.flamingos == 3 };
            CollectionAssert.AreEqual(new[] { Heights.Nicks }, fits.Where(p => told.All(t => t(p))));
            for (var i = 0; i < told.Length; i++) Assert.Greater(fits.Count(p => told.Where((_, k) => k != i).All(t => t(p))), 1, $"you wouldn't need number {i}");
            Assert.AreEqual(Heights.Telling, Heights.Clues.TakeWhile(c => c.tells != null).Count());
            Assert.AreEqual(Hunter.Partner, Levels.All[2].looks[Heights.Nick]);
        }

        /// Every one of them can be walked up to and seen, and with the lockdown on there's still a way out from his front room.
        [Test]
        public void You_can_read_everything_and_get_out_of_the_lockdown()
        {
            Build(2);
            Routes.Lay(root.transform);
            var level = Levels.All[2];
            var path = new UnityEngine.AI.NavMeshPath();
            var wrong = "";
            Vector3 Walk(Vector3 from, Vector3 to)
            {
                for (var i = 0; i < 6 && Routes.Find(from, to, path); i++)
                {
                    var gone = Vector3.Distance(from, path.corners[^1]);
                    from = path.corners[^1];
                    if (gone < 100) break;
                }
                return from;
            }
            foreach (var clue in Heights.Clues)
            {
                var end = Walk(level.spawn, clue.at + Vector3.down * 45);
                var eye = end + Vector3.up * 64;
                if (Vector3.Distance(eye, clue.at) > 115) wrong += $"{clue.title}: {Vector3.Distance(eye, clue.at):0} away at {end}\n";
            }
            Put(Heights.Leaves.Where(l => !l.opens));
            foreach (var (at, yaw) in Heights.Blocks) Put(at, yaw, new(160, 52, 16));
            Put(Heights.Van.at, Heights.Van.yaw, new(80, 92, 190));
            Physics.SyncTransforms();
            Routes.Lay(root.transform);
            var out_ = Walk(Heights.Nicks.Of(-100, 13, 40), level.exit.Value);
            if (Vector3.Distance(out_, level.exit.Value) > 60) wrong += $"out of his house you get to {out_}\n";
            Assert.IsEmpty(wrong);
        }

        /// Three things in three directions, each to be had without either of the others, and everything there's to read can be
        /// walked up to. The gate wants the power on first.
        [Test]
        public void What_you_need_in_the_forest_can_be_had_in_any_order()
        {
            Build(Levels.Forest);
            Put(Woods.Needs[0].gate, 0, new(Woods.Needs[0].wide, Woods.Needs[0].high, 12));
            Physics.SyncTransforms();
            Routes.Lay(root.transform);
            var path = new UnityEngine.AI.NavMeshPath();
            var wrong = "";
            Vector3 Walk(Vector3 from, Vector3 to)
            {
                for (var i = 0; i < 9 && Routes.Find(from, to, path); i++)
                {
                    var gone = Vector3.Distance(from, path.corners[^1]);
                    from = path.corners[^1];
                    if (gone < 100) break;
                }
                return from;
            }
            Vector3 cars = new(0, 1, 2680);
            foreach (var need in Woods.Needs)
                foreach (var from in Woods.Needs.Where(n => n != need).Select(n => n.at).Append(cars))
                    if (Walk(from, need.at) is var end && Vector3.Distance(end, need.at) > 60) wrong += $"from {from} to {need.Name} you get to {end}\n";
            foreach (var clue in Woods.Clues)
            {
                var eye = Walk(cars, clue.at + Vector3.down * 45) + Vector3.up * 64;
                if (Vector3.Distance(eye, clue.at) > 115) wrong += $"{clue.title}: {Vector3.Distance(eye, clue.at):0} away at {eye}\n";
            }
            Assert.IsEmpty(wrong);
            Assert.AreEqual(Woods.Needs[1].at, Woods.Needs[0].power);
            foreach (var prop in new[] { "KeyKeys", "KeyHand", "Generator", "CarTom" }) Assert.IsTrue(Kit.I.Prop(prop), prop);
            var all = Levels.All[Levels.Forest];
            Assert.LessOrEqual(all.stops.Length * 2, 31, "they're kept as bits, twice over");
            Assert.AreEqual(Woods.Last.to, all.locks[0].first, "the ones who wait for the bonfire are the last before the ambushes");
        }

        /// The train's the only way through to the quay, it fits all the way there, and everything that sends it can be got at first.
        [Test]
        public void The_yard_lets_nobody_through_but_the_train()
        {
            Build(3);
            var wrong = "";
            for (var far = Freight.Waits; far <= Freight.Stops; far += 40)
                foreach (var (middle, half, apart) in new[] { (far, new Vector3(56, 74, 268), 185), (far - 782, new Vector3(56, 60, 496), 370) })
                {
                    Vector3 front = Freight.Along(middle + apart).at, back = Freight.Along(middle - apart).at;
                    foreach (var thing in Physics.OverlapBox((front + back) / 2 + Vector3.up * (half.y + 12), half, Quaternion.LookRotation(front - back), World.Mask))
                        wrong += $"{far:0} along, something at {thing.bounds.center} across {thing.bounds.size}\n";
                }
            Assert.IsEmpty(wrong);
            Put(Freight.Door, 0, Freight.DoorSize);
            Physics.SyncTransforms();
            var been = new System.Collections.Generic.Dictionary<Vector3Int, int>();
            Holes(new() { Levels.All[3].spawn }, new Portal[0], been);
            bool Reached(Vector3 what) => been.Keys.Any(c => Vector3.Distance(new(c.x * Across, c.y * Up, c.z * Across), what) < 70);
            foreach (var (what, name) in new[] { (Freight.Points, "the points"), (Freight.Throttle, "the train"), (Freight.Needs[0].at, "the eye") }) Assert.IsTrue(Reached(what), name);
            var round = been.Keys.Select(c => new Vector3(c.x * Across, c.y * Up, c.z * Across)).Where(p => p.z > Freight.Door.z + 20).OrderBy(p => p.z).Take(12);
            Assert.IsEmpty(string.Join(" ", round), "past the door");
            foreach (var (what, name) in new[] { (Freight.Dock, "the dock"), (Freight.Needs[1].at, "the hand"), (Freight.Console, "the crane") }) Assert.IsFalse(Reached(what), name);
            foreach (var prop in new[] { "Loco", "Flatcar", "CrateOne", "LeverRed", "CraneTrolley", "CraneHand", "ReaderHand" }) Assert.IsTrue(Kit.I.Prop(prop), prop);
            Assert.AreEqual(Freight.Last.to, Levels.All[3].locks[0].first, "the ones who come for the crane are the last before the ambushes");
            Assert.LessOrEqual(Levels.All[3].stops.Length * 2, 31, "they're kept as bits, twice over");
        }

        /// You're unpacked with room to stand, everything there is to read can be got near, and the wheel goes round smoothly with a hand on it.
        [Test]
        public void The_ship_can_be_read_woken_and_turned_round()
        {
            var level = Levels.All[4];
            Build(4);
            Physics.SyncTransforms();
            var been = new System.Collections.Generic.Dictionary<Vector3Int, int>();
            Holes(new() { level.spawn }, new Portal[0], been);
            foreach (var clue in Passage.Words) Assert.IsTrue(been.Keys.Any(c => Vector3.Distance(new(c.x * Across, c.y * Up + 60, c.z * Across), clue.at) < 110), clue.title);
            Assert.IsTrue(been.Keys.Any(c => c.y * Up < -380 && Movement.Flat(new Vector3(c.x * Across, 0, c.z * Across) - Passage.Heart).magnitude < 300), "no getting near her");
            foreach (var prop in new[] { "CrateOne", "CrateLid", "Helm", "HelmWheel", "HelmHand", "Lifeboat", "Launch", "Davits", "Dangling" }) Assert.IsTrue(Kit.I.Prop(prop), prop);
            Assert.AreEqual(Passage.Last.to, level.locks[0].first, "the ones she wakes are the last before the ambushes");
            Assert.LessOrEqual(level.stops.Length * 2, 31, "they're kept as bits, twice over");
            for (var t = 0f; t < 15; t += 0.02f)
            {
                Assert.LessOrEqual(Passage.Spun(t), Passage.Spun(t + 0.02f) + 1e-3f, $"the wheel goes back at {t}");
                var hands = new[] { Passage.Hold(0, t), Passage.Hold(1, t) };
                if (t > 1) Assert.Less(Mathf.Min(hands[0].off, hands[1].off), 0.05f, $"nobody has the wheel at {t}");
                for (var i = 0; i < 2; i++) Assert.Less(Mathf.Abs(Passage.Hold(i, t + 0.02f).round - hands[i].round), 14, $"hand {i} jumps at {t}");
            }
        }

        /// From behind you can get right up to them; in front you can't.
        [Test]
        public void They_see_what_is_in_front_of_them()
        {
            Assert.IsTrue(Hunter.Notices(Vector3.forward, new(0, 0, 2000)));
            Assert.IsTrue(Hunter.Notices(Vector3.forward, new(1000, 0, 10)), "out of the corner of their eye");
            Assert.IsFalse(Hunter.Notices(Vector3.forward, new(0, 0, -600)));
            Assert.IsTrue(Hunter.Notices(Vector3.forward, new(0, 0, -100)), "breathing down their neck");
        }

        /// Somebody to run at you and somebody to shoot, everywhere. All of one or the other is a crowd.
        [Test]
        public void Every_level_has_some_who_rush_you_and_some_who_keep_away([Values(1, 2, 3, 4, 5, 7)] int index)
        {
            var kinds = Levels.All[index].looks.Where(look => look is not (16 or 17)).Select(Hunter.KindOf).ToArray();
            Assert.That(kinds.Count(k => k == Hunter.Kind.Rush) / (float)kinds.Length, Is.InRange(0.1f, 0.7f), "rush");
            Assert.That(kinds.Count(k => k == Hunter.Kind.Shoot) / (float)kinds.Length, Is.InRange(0.2f, 0.9f), "keep away");
        }

        /// They come down where they meant to, by the same movement code as everybody's.
        [Test]
        public void A_jump_lands_where_it_was_aimed([Values(130, 340)] float far)
        {
            root = new GameObject("Floor") { layer = World.Layer };
            root.AddComponent<BoxCollider>().size = new(4000, 20, 4000);
            root.transform.position = Vector3.down * 10;
            Physics.SyncTransforms();
            var tuning = ScriptableObject.CreateInstance<MovementTuning>();
            var state = MovementState.At(Vector3.up * 0.1f);
            for (var i = 0; i < 10; i++) state = Movement.Step(state, default, tuning, 1f / 60);
            state.velocity = Hunter.Arc(state.position, new(0, 0, far), 0.5f, tuning.gravity);
            state.onGround = false;
            var steps = 0;
            do state = Movement.Step(state, default, tuning, 1f / 60); while (!state.onGround && ++steps < 120);
            Assert.That(steps / 60f, Is.InRange(0.4f, 0.6f), "seconds");
            Assert.AreEqual(far, state.position.z, 20);
        }

        const int Across = 32, Up = 32, Climb = 320;

        static System.Collections.Generic.List<(Vector3 at, Vector3 stood)> Holes(System.Collections.Generic.List<Vector3> starts, Portal[] ways, System.Collections.Generic.Dictionary<Vector3Int, int> spent = null)
        {
            spent ??= new();
            // By how much of a jump's been used, least first.
            var next = Enumerable.Range(0, Climb / Up + 1).Select(_ => new System.Collections.Generic.Queue<(Vector3Int at, Vector3 stood)>()).ToArray();
            var doors = ways.Select(w => (at: w.transform.position, out_: w.transform.forward, back: Quaternion.Inverse(w.transform.rotation), w.size)).ToArray();
            var holes = new System.Collections.Generic.List<(Vector3 at, Vector3 stood)>();
            static Vector3 Place(Vector3Int c) => new(c.x * Across, c.y * Up, c.z * Across);
            static bool Free(Vector3 feet) => !Physics.CheckCapsule(feet + Vector3.up * 17, feet + Vector3.up * 56, 15, World.Mask, QueryTriggerInteraction.Ignore);
            bool Taken(Vector3 from, Vector3 to)
            {
                foreach (var (middle, out_, back, size) in doors)
                {
                    if ((middle - from).sqrMagnitude > 4e5f) continue;
                    float a = Vector3.Dot(from + Vector3.up * 36 - middle, out_), b = Vector3.Dot(to + Vector3.up * 36 - middle, out_);
                    if (a < 0 == b < 0) continue;
                    var local = back * (to + Vector3.up * 36 - middle);
                    if (Mathf.Abs(local.x) <= size.x / 2 + 16 && Mathf.Abs(local.y) <= size.y / 2 + 36) return true;
                }
                return false;
            }
            foreach (var at in starts)
            {
                var c = new Vector3Int(Mathf.RoundToInt(at.x / Across), Mathf.CeilToInt(at.y / Up), Mathf.RoundToInt(at.z / Across));
                if (!Free(Place(c)) || spent.ContainsKey(c)) continue;
                spent[c] = 0;
                next[0].Enqueue((c, at));
            }
            while (spent.Count < 3000000 && System.Array.Find(next, q => q.Count > 0) is { } least)
            {
                var (c, stood) = least.Dequeue();
                var used = spent[c];
                if (used < System.Array.IndexOf(next, least) * Up) continue;
                var here = Place(c);
                var down = Place(c + Vector3Int.down);
                var under = Free(down) && !Taken(here, down);
                if (!under) (used, spent[c], stood) = (0, 0, here);
                // Past a doorway in the floor is somewhere else; past nothing at all is a hole.
                else if (!Physics.Raycast(here + Vector3.up * 20, Vector3.down, 20000, World.Mask, QueryTriggerInteraction.Ignore) && !doors.Any(w => Mathf.Abs(w.out_.y) > 0.9f && w.at.y < here.y + 40 && Mathf.Abs(here.x - w.at.x) < w.size.x / 2 + 20 && Mathf.Abs(here.z - w.at.z) < w.size.y / 2 + 20))
                {
                    holes.Add((here, stood));
                    continue;
                }
                void Go(Vector3Int to, int cost)
                {
                    if (used + cost > Climb || (spent.TryGetValue(to, out var was) && was <= used + cost)) return;
                    var there = Place(to);
                    if (!Free(there) || Taken(here, there)) return;
                    spent[to] = used + cost;
                    next[(used + cost) / Up].Enqueue((to, stood));
                }
                if (under) Go(c + Vector3Int.down, 0);
                Go(c + Vector3Int.up, Up);
                foreach (var way in new[] { Vector3Int.left, Vector3Int.right, Vector3Int.forward, Vector3Int.back }) Go(c + way, 0);
            }
            Debug.Log($"HOLES looked in {spent.Count} places");
            return holes;
        }

        /// Going through one doorway and straight back leaves you where you were, whichever way they face and whatever size they are.
        [Test]
        public void A_doorway_leads_out_of_the_front_of_the_other_one()
        {
            root = new GameObject("Doorways");
            var a = Portal.Put(root.transform, new(0, 57, 0), Quaternion.identity, new(96, 114));
            var b = Portal.Put(root.transform, new(900, 114, 300), Quaternion.Euler(0, 90, 0), new(192, 228));
            (a.to, b.to) = (b, a);
            Assert.IsTrue(a.Crossed(new(10, 50, 4), new(0, 0, -8), out var at));
            Assert.AreEqual(0.5f, at, 1e-4f);
            Assert.IsFalse(a.Crossed(new(10, 50, -4), new(0, 0, 8), out _), "from behind");
            Assert.IsFalse(a.Crossed(new(60, 50, 4), new(0, 0, -8), out _), "past the edge");
            Assert.AreEqual(2, a.Growth, 1e-4f);
            var place = new Vector3(20, 30, -10);
            var there = a.Beyond(place);
            Assert.Greater(there.x, 900, "out of the back");
            Assert.Less(Vector3.Distance(place, b.Beyond(there)), 0.01f);
        }

        [Test]
        public void The_way_out_is_told_from_where_you_look()
        {
            Assert.AreEqual("AHEAD 25 M", Hud.Way(new Vector3(0, 0, 1000), 0));
            Assert.AreEqual("RIGHT 25 M", Hud.Way(new Vector3(1000, 0, 0), 0));
            Assert.AreEqual("BEHIND 25 M, UP", Hud.Way(new Vector3(0, 900, -1000), 0));
            Assert.AreEqual("LEFT 25 M, DOWN", Hud.Way(new Vector3(0, -900, 1000), Mathf.PI / 2));
        }

        /// The opening finds its pieces by name.
        [Test]
        public void The_opening_has_everything_it_needs()
        {
            Assert.IsTrue(Kit.I.Prop("Laid").transform.Find("ArmR"), "an arm to reach with");
            Assert.IsTrue(Kit.I.Prop("Stuck").transform.Find("Fist"), "a hand on the knife");
            foreach (var sound in new[] { "Chant", "Applause", "Heartbeat1", "Rip1" }) Assert.IsTrue(System.Array.Exists(Kit.I.sounds, s => s.name == sound || s.name == sound.TrimEnd('1')), sound);
            var level = Levels.All[Levels.Forest];
            Assert.IsEmpty(level.guns, "you start with the knife and nothing else");
            Assert.IsTrue(System.Array.Exists(level.looks, l => l == 8), "nobody to fight");
        }

        /// The pipeline drops lights on layers without a name, and then guns and hands go black at night.
        [Test]
        public void Hyper_beats_every_heart_rate_and_lasts_less_than_any()
        {
            var heart = Kit.I.heart;
            foreach (var tier in heart.tiers)
            {
                Assert.AreEqual(1, tier.attack, $"{tier.name} shoots faster");
                Assert.IsTrue(heart.hyper.bpm > tier.bpm && heart.hyper.attack > tier.attack && heart.hyper.speed > tier.speed && heart.hyper.reload < tier.reload && heart.hyper.damage >= tier.damage && heart.hyper.lasts < tier.lasts, tier.name);
            }
            Assert.Greater(heart.hyperHurt, 1);
            Assert.AreEqual(1, Boosts.Of(heart.hyper, 0).attack, "an empty heart shoots faster");
        }

        [Test]
        public void A_clamped_heart_holds_less_until_the_clamps_come_off()
        {
            var heart = new HeartRules();
            heart.Clamp(1);
            Assert.AreEqual(0.75f, heart.blood);
            heart.Clamp(5);
            Assert.AreEqual(0.5f, heart.room, "however many doctors, you've half a heart");
            Assert.IsFalse(heart.Squeeze(1, Kit.I.heart), "it's already as full as it goes");
            heart.Clamp(0);
            Assert.IsTrue(heart.Squeeze(1, Kit.I.heart));
            Assert.AreEqual(1, heart.blood);
        }

        /// Hammering at it has to cost you something at every rate, and timing it has to be worth the trouble.
        [Test]
        public void Squeezing_on_the_beat_beats_squeezing_fast([Values(0, 1, 2, 3, 4, 5)] int rate)
        {
            var t = Kit.I.heart;
            var tier = rate < t.tiers.Length ? t.tiers[rate] : t.hyper;
            // How much blood a second you gain by trying eight times a second, or only on the beat.
            float Gain(bool timed)
            {
                const float Dt = 1 / 60f;
                var heart = new HeartRules { bpm = tier.bpm, blood = 0.01f, sinceBeat = 0 };
                var got = 0f;
                var wants = false;
                for (var i = 0; i < 60 * 60; i++)
                {
                    heart.sinceSqueeze += Dt;
                    if ((heart.sinceBeat += Dt) >= 60f / tier.bpm) heart.sinceBeat -= 60f / tier.bpm;
                    wants |= (timed ? heart.OnBeat(t) && heart.Ready(t) : i % 8 == 0) && heart.Try(t);
                    if (!wants || !heart.Ready(t)) continue;
                    wants = false;
                    heart.blood = 0.01f;
                    heart.Squeeze(t.squeeze, t);
                    got += heart.blood - 0.01f;
                }
                return got / 60;
            }
            float drain = 1 / tier.lasts, mashed = Gain(false);
            Assert.Greater(mashed, drain, "it can't be kept going at all");
            Assert.Greater(1 / (mashed - drain), 1.8f, "filled before anybody can do anything about it");
            if (tier.bpm >= 90) Assert.Greater(Gain(true), mashed, "no use waiting for the beat");
            Assert.Less(t.quickSqueeze / t.quickGap, 1 / t.tiers[2].lasts, "you'd never need to take it out");
        }

        [Test]
        public void A_run_comes_back_as_it_was()
        {
            var had = PlayerPrefs.GetString("Run");
            try
            {
                var city = System.Array.FindIndex(Levels.All, l => l.city);
                var guns = new Weapons(city);
                guns.Restock(3);
                var upgrades = new Upgrades();
                upgrades.Take(new Upgrades.Offer { weapon = WeaponKind.Rifle });
                upgrades.Take(new Upgrades.Offer { perk = Perk.Pulse });
                var hearts = Levels.All[city].hearts;
                var at = Levels.All[city].stops[3];
                var run = new Run { level = city, tier = 4, perk = Perk.Pulse, hyped = true, upgrades = upgrades, stopped = true, stop = new() { at = at, next = 4, kills = 7, clock = 81.3f, blocked = true, dead = new() { 0, 5 }, taken = hearts.ToList(), weapons = guns.Keep() } };
                run.secrets.Add(hearts[1]);
                run.secretLevels.Add(city);
                Run.Keep(run);
                var back = Run.Read();
                Assert.IsNotNull(back);
                Assert.AreEqual((city, 4, Perk.Pulse, true, false), (back.level, back.tier, back.perk, back.hyped, back.woken));
                Assert.AreEqual((1, 0, 1), (back.upgrades.Level(WeaponKind.Rifle), back.upgrades.Level(WeaponKind.Knife), back.upgrades.Level(Perk.Pulse)));
                // To the last digit: that's how they're looked up.
                Assert.IsTrue(hearts.All(new System.Collections.Generic.HashSet<Vector3>(back.stop.taken).Contains) && back.secrets[0].Equals(hearts[1]) && back.stop.at.Equals(at));
                CollectionAssert.AreEqual(new[] { 0, 5 }, back.stop.dead);
                Assert.AreEqual((4, 7, 81.3f, true, guns.Rockets), (back.stop.next, back.stop.kills, back.stop.clock, back.stop.blocked, new Weapons(back.stop.weapons).Rockets));
                run.stopped = false;
                run.stop = null;
                Run.Keep(run);
                Assert.IsFalse(Run.Read().stopped, "sent to a checkpoint that never was");
                foreach (var bad in new[] { 0, Levels.All.Length })
                {
                    run.level = bad;
                    Run.Keep(run);
                    Assert.IsNull(Run.Read(), $"level {bad}");
                }
                Assert.IsNull(Run.Kept);
            }
            finally
            {
                PlayerPrefs.SetString("Run", had);
            }
        }

        [Test]
        public void Any_key_can_be_changed_and_none_does_two_things()
        {
            var had = PlayerPrefs.GetString("keys");
            try
            {
                GameInput.Unbind();
                Assert.AreEqual("LEFT CTRL OR C", GameInput.Name(Act.Slide, true));
                CollectionAssert.AllItemsAreUnique(GameInput.Acts.SelectMany(a => a.usual));
                CollectionAssert.AreEquivalent(System.Enum.GetValues(typeof(Act)).Cast<Act>().Where(a => a != Act.Count), GameInput.Acts.Select(a => a.act), "something can't be changed");
                GameInput.Bind(Act.Quick, (int)UnityEngine.InputSystem.Key.C);
                GameInput.Bind(Act.Jump, (int)UnityEngine.InputSystem.Key.W);
                GameInput.Bind(Act.Dash, 1010);
                GameInput.Reread(); // the next session
                Assert.AreEqual("LEFT CTRL", GameInput.Name(Act.Slide, true));
                Assert.AreEqual("WHEEL UP", GameInput.Name(Act.Dash));
                CollectionAssert.AreEqual(new[] { (int)UnityEngine.InputSystem.Key.W }, GameInput.Of(Act.Jump));
                Assert.AreEqual("NOTHING", GameInput.Name(Act.Forward), "one key for two things");
                PlayerPrefs.SetString("keys", "Jump:9999,-3,x;Nonsense:5;Dash");
                GameInput.Reread();
                Assert.AreEqual("NOTHING", GameInput.Name(Act.Jump));
                Assert.AreEqual("LEFT SHIFT", GameInput.Name(Act.Dash));
                GameInput.Unbind();
                Assert.AreEqual("SPACE", GameInput.Name(Act.Jump));

                // And from the keys themselves.
                var keyboard = UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Keyboard>();
                try
                {
                    void Down(params UnityEngine.InputSystem.Key[] keys)
                    {
                        UnityEngine.InputSystem.InputSystem.QueueStateEvent(keyboard, new UnityEngine.InputSystem.LowLevel.KeyboardState(keys));
                        UnityEngine.InputSystem.InputSystem.Update();
                    }
                    Down(UnityEngine.InputSystem.Key.K);
                    Assert.IsFalse(GameInput.Held(Act.Forward));
                    GameInput.Bind(Act.Forward, (int)UnityEngine.InputSystem.Key.K);
                    Assert.IsTrue(GameInput.Held(Act.Forward));
                    Assert.AreEqual(Vector2.up, GameInput.Move());
                    Down(UnityEngine.InputSystem.Key.W);
                    Assert.AreEqual(Vector2.zero, GameInput.Move(), "the old one still works");
                }
                finally
                {
                    UnityEngine.InputSystem.InputSystem.RemoveDevice(keyboard);
                }
            }
            finally
            {
                PlayerPrefs.SetString("keys", had);
                GameInput.Reread();
            }
        }

        /// Going where it says, a bit at a time, gets you from every place you come back to to the next one.
        [Test]
        public void Your_heart_knows_the_way_from_every_checkpoint([Values(1, 2, 3, 4, 5, 7)] int index)
        {
            Build(index);
            Routes.Lay(root.transform);
            var level = Levels.All[index];
            var from = level.spawn;
            var lost = "";
            foreach (var to in level.stops)
            {
                var at = from;
                // Not from one part of the City to the next: there's a train to catch in between.
                for (var i = 0; i < 60 && (at - to).magnitude > 90 && (!level.city || City.Where(from) == City.Where(to)); i++)
                {
                    var next = Onward.First(at, to);
                    // Up on to the roof of the train there's only jumping.
                    if (next == to && to.y < at.y + 100 && !Routes.Open(at, to - at)) lost += $"through a wall from {at} to {to}\n";
                    if (next == to || (next - at).magnitude < 1) break;
                    at = next;
                }
                from = to;
            }
            Assert.IsEmpty(lost);
            Assert.AreEqual((1f, 1f, 0f), (Onward.Pull(0), Onward.Pull(-10), Onward.Pull(180)));
            Assert.That(Onward.Pull(50), Is.InRange(0.3f, 0.7f));
        }

        [Test]
        public void What_you_hold_has_a_light_of_its_own() => Assert.AreEqual("Held", RenderingLayerMask.RenderingLayerToName(1));

        /// The game multiplies a glowing part's light by its picture, so black paint there puts it out.
        [Test]
        public void Nothing_that_glows_is_painted_black([Values("Torch", "Jars", "Altar", "Lamp", "Clock", "Furnace", "HouseMint", "HouseBlue", "DevoutA", "Zombie", "Sailor", "Deckhand", "Medic", "Constable", "Riot", "TerraceA", "ShopMeats", "Marquee", "CarCommuter", "Tower", "TowerDoors", "StreetLamp", "Foremast", "Monitor", "LightBox", "TheatreLamp", "Ambulance", "Sister", "Porter", "Doctor")] string name)
        {
            var model = UnityEditor.AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Models/{name}.fbx");
            var picture = new Texture2D(2, 2);
            picture.LoadImage(System.IO.File.ReadAllBytes($"Assets/Models/{name}.png"));
            var lit = 0;
            foreach (var r in model.GetComponentsInChildren<Renderer>())
            {
                var mesh = r is SkinnedMeshRenderer skin ? skin.sharedMesh : r.GetComponent<MeshFilter>().sharedMesh;
                var uvs = mesh.uv;
                for (var i = 0; i < r.sharedMaterials.Length; i++)
                {
                    if (!r.sharedMaterials[i].name.Contains("glow_")) continue;
                    var corners = mesh.GetTriangles(i);
                    for (var t = 0; t < corners.Length; t += 3)
                    {
                        var uv = (uvs[corners[t]] + uvs[corners[t + 1]] + uvs[corners[t + 2]]) / 3;
                        if (picture.GetPixelBilinear(uv.x, uv.y).maxColorComponent > 0.3f) lit++;
                        else lit--;
                    }
                }
            }
            Object.DestroyImmediate(picture);
            Assert.Greater(lit, 0, "most of what glows is dark");
        }

        /// The storm asks for these by name, and only the ship has one.
        [Test]
        public void The_ship_has_a_storm_and_a_sea_to_have_it_on()
        {
            var ship = System.Array.FindIndex(Levels.All, l => l.storm);
            Assert.AreEqual("THE SHIP", Levels.All[ship].name);
            Build(ship);
            Assert.IsTrue(root.GetComponentInChildren<Sea>());
            foreach (var sound in new[] { "Thunder", "Groan", "Wave", "Tannoy" }) Assert.IsTrue(System.Array.Exists(Kit.I.sounds, s => s.name.TrimEnd('1', '2', '3', '4') == sound), sound);
            // Bright at once, gone in a second, and over before the next.
            Assert.Greater(Storm.Glare(0), 0.95f);
            Assert.Less(Storm.Glare(1.2f), 0.01f);
            Assert.Less(Storm.Furthest, Storm.Soonest);
            var before = float.NegativeInfinity;
            foreach (var (z, words) in Levels.All[ship].calls)
            {
                Assert.Greater(z, before, words);
                before = z;
            }
        }

        [Test]
        public void Levels_run_in_order_and_training_goes_nowhere()
        {
            Assert.AreEqual(2, Levels.Next(1));
            Assert.AreEqual(3, Levels.Next(2));
            Assert.AreEqual(4, Levels.Next(3));
            Assert.AreEqual(5, Levels.Next(4));
            Assert.AreEqual(6, Levels.Next(5));
            Assert.AreEqual(7, Levels.Next(6));
            Assert.AreEqual(0, Levels.Next(7));
            Assert.AreEqual(0, Levels.Next(Levels.Training));
        }

        /// The small one in front, two of a kind left alone, and nothing moved that only shares an edge.
        [Test]
        public void Faces_in_the_same_place_are_brought_apart()
        {
            static Parting.Face Square(float x, float size, float z, int alike) => new() { normal = Vector3.back, alike = alike, pieces = new[] { new[] { new Vector3(x, 0, z), new Vector3(x, size, z), new Vector3(x + size, size, z), new Vector3(x + size, 0, z) } } };
            var lifts = Parting.Lifts(new[] { Square(10, 5, 0, 1), Square(0, 100, 0, 2), Square(20, 50, 0, 2), Square(100, 40, 0, 3), Square(10, 4, -0.1f, 4) }, 0.25f);
            Assert.AreEqual(0.25f, lifts[0], 1e-4f);
            Assert.AreEqual(0, lifts[1]);
            Assert.AreEqual(0, lifts[2]);
            Assert.AreEqual(0, lifts[3]);
            Assert.AreEqual(0.4f, lifts[4], 1e-4f);
        }

        /// Everybody who shoots has a muzzle to light up, whatever's been done to their model.
        [Test]
        public void GunsGlow()
        {
            foreach (var body in Resources.Load<Kit>("Kit").hunters)
            {
                if (body.name.StartsWith("Commuter") || body.name is "HunterF" or "Handler" or "Stoker" or "Nick" or "Surgeon") continue; // no gun
                var skins = body.GetComponentsInChildren<SkinnedMeshRenderer>();
                var skin = System.Array.FindLast(skins, s => s.name != "Shield");
                Assert.That(skin.sharedMaterials, Has.Some.Matches<Material>(m => m && m.name.Contains("glow_muzzle")), $"{body.name}: {string.Join(", ", System.Array.ConvertAll(skins, k => $"{k.name} [{string.Join(", ", System.Array.ConvertAll(k.sharedMaterials, m => m ? m.name : "none"))}]"))}");
            }
        }

        /// One level goes as the next comes, and mustn't take the next one's sun with it.
        [Test]
        public void Every_level_has_its_own_sun()
        {
            Game.Dress(Levels.All[1].mood);
            var last = RenderSettings.sun.gameObject;
            var gone = UnityEditor.SceneManagement.EditorSceneManager.NewPreviewScene();
            UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(last, gone);
            Game.Dress(Levels.All[2].mood);
            var next = RenderSettings.sun.gameObject;
            UnityEditor.SceneManagement.EditorSceneManager.ClosePreviewScene(gone);
            Assert.IsTrue(next, "it went with the last level");
            Object.DestroyImmediate(next);
        }
    }
}
