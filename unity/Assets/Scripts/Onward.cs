using UnityEngine;
using UnityEngine.AI;

namespace PumpDump
{
    /// The way on, as your heart feels it: held out in front of you it beats harder the nearer you're facing it.
    public static class Onward
    {
        /// Degrees off that are as good as straight at it, and that are no good at all.
        const float Straight = 15, Lost = 85;
        /// Corners nearer than this you've as good as turned.
        const float Turned = 80;
        const float Every = 0.25f;

        static NavMeshPath path;
        static float looked;
        static Vector3? next;

        /// Where you should be getting to: the next checkpoint, then out. If there's a gate shut before that, then to it, or first
        /// to what opens it.
        public static Vector3? Goal(Game game)
        {
            var level = game.Level;
            if (game.Tower) return (game.Tower.Open ? null : Nearest(game)) ?? game.Tower.Lift;
            if (game.Estate) return game.Estate.Goal;
            var goal = game.NextStop ?? level.exit;
            if (game.Shut is { } gate && gate && !(goal?.z < gate.plan.gate.z)) return gate.Carried ? gate.plan.gate : gate.plan.at;
            if (game.NextStop is not { } stop) return goal;
            // The train's last checkpoint isn't its end: that's the handle in the cab.
            if (game.City && game.City.Here == City.Place.Train && City.Where(stop) == City.Place.Office) return Levels.Aboard(5, 30, 0, 60);
            return stop;
        }

        static Vector3? Nearest(Game game)
        {
            Vector3? best = null;
            var least = float.PositiveInfinity;
            var from = game.Player.State.position;
            foreach (var target in Target.All)
            {
                if (!target.Alive || target is Hunter { Harmless: true } or Hunter { Dormant: true }) continue;
                var off = (target.Feet - from).sqrMagnitude;
                if (off < least) (least, best) = (off, target.Feet);
            }
            return best;
        }

        /// Which point to make for first, on foot; straight there if there's no walking it. A long way is only worked out in
        /// part, but that part's right.
        public static Vector3 First(Vector3 from, Vector3 to)
        {
            path ??= new NavMeshPath();
            if (!Routes.Find(from, to, path)) return to;
            foreach (var corner in path.corners) if (Movement.Flat(corner - from).magnitude > Turned) return corner;
            return to;
        }

        /// 0 to 1, by how many degrees off you're facing.
        public static float Pull(float off) => Mathf.InverseLerp(Lost, Straight, Mathf.Abs(off));

        public static float Pull(Game game)
        {
            var from = game.Player.State.position;
            if (Mathf.Abs(Time.time - looked) > Every)
            {
                looked = Time.time;
                next = Goal(game) is { } goal ? First(from, goal) : null;
            }
            if (next is not { } at) return HeartRules.Unsure;
            var to = at - from;
            return Pull(Mathf.DeltaAngle(game.Player.Yaw * Mathf.Rad2Deg, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg));
        }
    }
}
