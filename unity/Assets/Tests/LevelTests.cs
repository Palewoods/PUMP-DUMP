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

        [Test]
        public void Everyone_stands_on_something_with_room_round_them([NUnit.Framework.Range(0, 3)] int index)
        {
            Build(index);
            var level = Levels.All[index];
            Assert.Less(Mathf.Abs(Drop(level.spawn)), 3, "start");
            Assert.IsTrue(Fits(level.spawn), "start");
            for (var i = 0; i < level.hunters.Length; i++)
            {
                Assert.Less(Mathf.Abs(Drop(level.hunters[i])), 3, $"hunter {i}");
                Assert.IsTrue(Fits(level.hunters[i]), $"hunter {i} is stuck in something");
            }
            foreach (var dummy in level.dummies) Assert.Less(Mathf.Abs(Drop(dummy)), 3, "dummy");
            if (level.exit is { } exit) Assert.Less(Mathf.Abs(Drop(exit)), 12, "exit");
        }

        [Test]
        public void Everybody_can_bend_and_stands_six_feet_tall([NUnit.Framework.Range(0, 4)] int who)
        {
            root = Object.Instantiate(who < 4 ? Kit.I.hunters[who] : Kit.I.zombie);
            var skin = root.GetComponentInChildren<SkinnedMeshRenderer>();
            Assert.IsTrue(skin, "no skin");
            foreach (var bone in new[] { "Hips", "Chest", "Head", "ThighL", "FootR" }) Assert.IsTrue(System.Array.Exists(skin.bones, b => b.name == bone), bone);
            Assert.IsTrue(who == 4 || System.Array.Exists(skin.sharedMaterials, m => m.name.Contains("glow_muzzle")), "nothing glows before a shot");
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
            Assert.That(high, Is.InRange(60, 85), "top of the head");
        }

        [Test]
        public void The_player_settles_at_every_start([NUnit.Framework.Range(0, 3)] int index)
        {
            Build(index);
            var tuning = ScriptableObject.CreateInstance<MovementTuning>();
            var state = MovementState.At(Levels.All[index].spawn);
            for (var i = 0; i < 60; i++) state = Movement.Step(state, default, tuning, 1f / 60);
            Assert.IsTrue(state.onGround);
            Assert.Less(Vector3.Distance(state.position, Levels.All[index].spawn), 5);
        }

        [Test]
        public void The_roofs_climb_a_jump_at_a_time()
        {
            // A jump and one more in the air, at least.
            var tuning = ScriptableObject.CreateInstance<MovementTuning>();
            for (var i = 1; i < Levels.WestRoofs.Length; i++)
            {
                var up = Levels.WestRoofs[i].height - Levels.WestRoofs[i - 1].height;
                Assert.Less(up, tuning.jumpHeight * (1 + tuning.airJumps));
            }
        }

        [Test]
        public void The_way_out_is_told_from_where_you_look()
        {
            Assert.AreEqual("AHEAD 25 M", Hud.Way(new Vector3(0, 0, 1000), 0));
            Assert.AreEqual("RIGHT 25 M", Hud.Way(new Vector3(1000, 0, 0), 0));
            Assert.AreEqual("BEHIND 25 M, UP", Hud.Way(new Vector3(0, 900, -1000), 0));
            Assert.AreEqual("LEFT 25 M, DOWN", Hud.Way(new Vector3(0, -900, 1000), Mathf.PI / 2));
        }

        [Test]
        public void Levels_run_in_order_and_training_goes_nowhere()
        {
            Assert.AreEqual(2, Levels.Next(1));
            Assert.AreEqual(3, Levels.Next(2));
            Assert.AreEqual(0, Levels.Next(3));
            Assert.AreEqual(0, Levels.Next(Levels.Training));
        }
    }
}
