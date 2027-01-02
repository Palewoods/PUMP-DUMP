using UnityEngine;
using UnityEngine.AI;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// The keys and the power have no gate of their own.
    public enum Piece { Hand, Eye, Keys, Power }

    /// A gate across the way on, and the part of somebody that opens it.
    public class Lock
    {
        public Piece piece;
        /// Whose it was, and where they might be, for anybody stood at the gate without it.
        public string whose, hint;
        /// Where it lies, and the middle of the gate's foot.
        public Vector3 at, gate;
        public float wide, high;
        /// What has to be running before it'll look at anything, by place, and what it says to you until then.
        public Vector3? power;
        public string dead;
        /// Who comes once you've picked it up: they aren't about until then. `first`: where in the level's people they start.
        public (int look, Vector3 at)[] ambush = { };
        public int first;
        /// Somebody's still using it: it isn't lying about until they've finished.
        public bool kept;
        public string Name => piece switch { Piece.Hand => $"{whose}'S HAND", Piece.Eye => $"{whose}'S EYE", _ => whose };
    }

    public class Gate : MonoBehaviour
    {
        /// How near you have to be, how long it takes to sink, and how thick it is.
        const float Near = 150, Takes = 1.3f, Deep = 12;

        public Lock plan;
        public bool Open { get; private set; }
        /// Stood at it, and it won't.
        public bool Asking { get; private set; }
        public bool Carried => Game.I.Taken.Contains(plan.at);
        public bool Live => plan.power is not { } at || Game.I.Taken.Contains(at);
        Transform leaf;
        Material lamp;
        float sunk, up = 1;

        /// Left down in the ground for somebody to drive over, 0, until they have.
        public float Up
        {
            set
            {
                up = value;
                leaf.localPosition = Vector3.down * (plan.high + 2) * (1 - Mathf.SmoothStep(0, 1, up));
                leaf.gameObject.SetActive(up > 0);
                leaf.GetComponent<NavMeshObstacle>().enabled = up == 1;
            }
        }

        /// One piece of a gate's leaf, `low` to `high`. Only what's on the floor is solid.
        public static void Slab(Transform leaf, float wide, string look, float low, float high, float deep)
        {
            var slab = GameObject.CreatePrimitive(PrimitiveType.Cube);
            (slab.name, slab.layer) = ("Metal", World.Layer);
            if (low > 0) Destroy(slab.GetComponent<Collider>());
            slab.transform.SetParent(leaf, false);
            slab.transform.localPosition = Vector3.up * (low + high) / 2;
            slab.transform.localScale = new(wide, high - low, deep);
            slab.GetComponent<Renderer>().material = new Material(Kit.I.Picture(look)) { mainTextureScale = new(wide / 128, (high - low) / (low > 0 ? high - low : 128)) };
        }

        public static Gate Put(Lock plan)
        {
            var gate = new GameObject("Gate").AddComponent<Gate>();
            gate.plan = plan;
            gate.transform.position = plan.gate;
            gate.leaf = new GameObject("Leaf").transform;
            gate.leaf.SetParent(gate.transform, false);
            void Slab(string look, float low, float high, float deep) => Gate.Slab(gate.leaf, plan.wide, look, low, high, deep);
            Slab("Corrugated", 0, plan.high, Deep);
            Slab("Hazard", plan.high * 0.3f, plan.high * 0.3f + 14, Deep + 3);
            var sign = Paint.Sign(plan.piece == Piece.Hand ? "HANDS ONLY" : "EYES ONLY", "Head", new Color(0.75f, 0.68f, 0.55f));
            sign.transform.SetParent(gate.leaf, false);
            sign.transform.SetLocalPositionAndRotation(new(0, plan.high * 0.68f, -Deep / 2 - 1.5f), Quaternion.identity);
            sign.transform.localScale = Vector3.one * Mathf.Min(plan.high * 0.16f, plan.wide * 0.11f);
            var way = gate.leaf.gameObject.AddComponent<NavMeshObstacle>();
            (way.carving, way.center, way.size) = (true, Vector3.up * plan.high / 2, new(plan.wide, plan.high, Deep + 20));

            var reader = Instantiate(Kit.I.Prop("Reader" + plan.piece), gate.transform).transform;
            reader.SetLocalPositionAndRotation(new(plan.wide / 2 + 30, 0, -34), Quaternion.Euler(0, 180, 0));
            var post = new GameObject("Metal") { layer = World.Layer }.AddComponent<BoxCollider>();
            post.transform.SetParent(reader, false);
            (post.center, post.size) = (Vector3.up * 39, new(30, 78, 18));
            var bulb = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Destroy(bulb.GetComponent<Collider>());
            bulb.transform.SetParent(reader, false);
            bulb.transform.localPosition = Vector3.up * 81;
            bulb.transform.localScale = new(9, 7, 7);
            gate.lamp = bulb.GetComponent<Renderer>().material = new Material(Kit.I.beacon);
            if (Game.I.Taken.Contains(plan.gate)) gate.Away();
            return gate;
        }

        void Away()
        {
            (Open, Asking, sunk) = (true, false, 1);
            leaf.gameObject.SetActive(false);
        }

        void FixedUpdate()
        {
            var game = Game.I;
            if (!game.Playing || sunk >= 1 || up < 1) return;
            if (Open)
            {
                sunk += Time.fixedDeltaTime / Takes;
                leaf.localPosition = Vector3.down * (plan.high + 2) * Mathf.SmoothStep(0, 1, sunk);
                game.Player.Shake(0.06f);
                if (sunk >= 1) Away();
                return;
            }
            var to = game.Player.State.position - plan.gate;
            var here = Mathf.Abs(to.x) < plan.wide / 2 + 60 && Mathf.Abs(to.z) < Near && Mathf.Abs(to.y) < plan.high;
            if (!Cheats.Free && !(here && Carried && Live))
            {
                if (here && !Asking) Sfx.At("Click", plan.gate + Vector3.up * 50);
                Asking = here;
                return;
            }
            (Open, Asking) = (true, false);
            leaf.GetComponent<NavMeshObstacle>().enabled = false;
            game.Taken.Add(plan.gate);
            Sfx.At("Chime", plan.gate + Vector3.up * 50);
            Sfx.At("Groan", plan.gate + Vector3.up * 50);
        }

        void Update() => lamp.SetColor("_BaseColor", Open ? new Color(0.35f, 1.6f, 0.4f) : !Live ? new Color(0.06f, 0.05f, 0.05f) : new Color(2, 0.2f, 0.12f) * (Mathf.Repeat(Time.time, 1) < 0.6f ? 1 : 0.35f));
    }
}
