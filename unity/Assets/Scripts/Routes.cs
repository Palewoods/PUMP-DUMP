using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace PumpDump
{
    /// Where people can walk in a level, worked out from everything solid in it, so they go round things and
    /// not into them. They'll drop off a ledge, but can't climb one.
    public static class Routes
    {
        /// How far down they'll jump, and how far from the map somebody can be and still be put on it.
        const float Drop = 420, Near = 90;

        static NavMeshDataInstance laid;

        public static void Lay(Transform level)
        {
            if (laid.valid) laid.Remove();
            var settings = NavMesh.GetSettingsByID(0);
            var tuning = Kit.I.movement;
            settings.agentRadius = tuning.capsuleRadius + 2;
            settings.agentHeight = tuning.capsuleHeight;
            settings.agentSlope = tuning.maxSlope;
            settings.agentClimb = tuning.stepHeight + 1;
            settings.ledgeDropHeight = Drop;
            settings.maxJumpAcrossDistance = 0;
            settings.overrideVoxelSize = true;
            settings.voxelSize = 6;
            settings.minRegionArea = 4000;
            var solid = new List<NavMeshBuildSource>();
            NavMeshBuilder.CollectSources(level, World.Mask, NavMeshCollectGeometry.PhysicsColliders, 0, true, new List<NavMeshBuildMarkup>(), false, solid);
            var bounds = new Bounds();
            foreach (var box in level.GetComponentsInChildren<BoxCollider>()) bounds.Encapsulate(box.bounds);
            laid = NavMesh.AddNavMeshData(NavMeshBuilder.BuildNavMeshData(settings, solid, bounds, Vector3.zero, Quaternion.identity));
        }

        /// The nearest place to stand, or null.
        static Vector3? On(Vector3 at, float within = Near) => NavMesh.SamplePosition(at, out var hit, within, NavMesh.AllAreas) ? hit.position : null;

        /// The way from one place to another, as near as it goes. False if there's none.
        public static bool Find(Vector3 from, Vector3 to, NavMeshPath path) =>
            On(from) is { } a && (On(to) ?? On(to, 500)) is { } b && NavMesh.CalculatePath(a, b, NavMesh.AllAreas, path) && path.status != NavMeshPathStatus.PathInvalid;

        static NavMeshPath heard;

        /// How far it is on foot, or as far as anything can be if there's no way.
        public static float Length(Vector3 from, Vector3 to)
        {
            heard ??= new NavMeshPath();
            if (!Find(from, to, heard) || heard.status != NavMeshPathStatus.PathComplete) return float.PositiveInfinity;
            var length = 0f;
            for (var i = 1; i < heard.corners.Length; i++) length += Vector3.Distance(heard.corners[i - 1], heard.corners[i]);
            return length;
        }

        /// Room to go straight this way, with no wall and no edge.
        public static bool Open(Vector3 from, Vector3 way) => On(from) is not { } a || !NavMesh.Raycast(a, a + way, out _, NavMesh.AllAreas);
    }
}
