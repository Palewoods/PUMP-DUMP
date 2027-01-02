using UnityEngine;
using UnityEngine.AI;

namespace PumpDump
{
    /// A steel blind across a doorway, which rolls up into what's over it.
    public class Blind
    {
        /// How long it takes to come down, and to go up.
        const float Drops = 1.1f, Opens = 2.4f;

        public Transform leaf;
        public float down;
        public bool shut;

        /// `foot`: the middle of the way it's across; `yaw`: the way it looks.
        public static Blind Hang(Transform on, Vector3 foot, float yaw, float wide, float high, bool shut, string says)
        {
            var leaf = new GameObject("Blind").transform;
            leaf.SetParent(on, false);
            leaf.SetPositionAndRotation(foot + Vector3.up * high, Quaternion.Euler(0, yaw + 180, 0));
            Gate.Slab(leaf, wide, "Corrugated", -high, 0, 10);
            Gate.Slab(leaf, wide, "Hazard", -high, -high + 14, 13);
            var sign = Paint.Sign(says, "Head", new Color(0.75f, 0.68f, 0.55f));
            sign.transform.SetParent(leaf, false);
            sign.transform.localPosition = new(0, -high * 0.42f, -6.6f);
            sign.transform.localScale = Vector3.one * Mathf.Min(high * 0.16f, wide * 0.11f);
            var way = leaf.gameObject.AddComponent<NavMeshObstacle>();
            (way.carving, way.center, way.size) = (true, Vector3.down * high / 2, new(wide, high, 30));
            var it = new Blind { leaf = leaf, shut = shut, down = shut ? 1 : 0 };
            it.Roll();
            return it;
        }

        void Roll()
        {
            leaf.localScale = new(1, Mathf.Max(down, 0.05f), 1);
            leaf.GetComponent<NavMeshObstacle>().enabled = down > 0.5f;
        }

        /// Whether it's just hit the floor.
        public bool Tick(float dt)
        {
            var to = shut ? 1 : 0;
            if (down == to) return false;
            down = Mathf.MoveTowards(down, to, dt / (shut ? Drops : Opens));
            Roll();
            if (down != 1) return false;
            Sfx.At("Boom", leaf.position, 0.8f);
            Sfx.At("Clank", leaf.position);
            Game.I.Player.Shake(0.9f);
            return true;
        }
    }
}
