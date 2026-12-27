using UnityEngine;

namespace PumpDump
{
    /// Every movement number. Edit Assets/Data/Movement in the inspector, even while playing.
    /// Units: game units (1 Unity unit = 1 inch), seconds, degrees.
    [CreateAssetMenu(menuName = "PUMP&DUMP/Movement tuning")]
    public class MovementTuning : ScriptableObject
    {
        [Header("Body")]
        public float capsuleRadius = 16;
        [Tooltip("Feet to top of head")] public float capsuleHeight = 72;
        public float eyeHeight = 60;

        [Header("Ground")]
        public float walkSpeed = 600;
        [Tooltip("Only while moving forwards")] public float sprintSpeed = 600;
        public float groundAccel = 9000;
        public float groundFriction = 9000;
        [Tooltip("How fast carried-in extra speed bleeds off while you keep moving")] public float overspeedDecel = 400;

        [Header("Slide")]
        public float slideStartSpeed = 0;
        public float slideMinSpeed = 0;
        [Tooltip("A slide always goes at least this fast")] public float slideSpeed = 750;
        public float slideBoost = 150;
        public float slideBoostCooldown = 0.5f;
        public float slideFriction = 0;
        public float slideSteer = 900;

        [Header("Dash")]
        public float dashCharges = 3;
        [Tooltip("Charges per second")] public float dashRecharge = 1.6f;
        public float dashSpeed = 2400;
        public float dashTime = 0.15f;
        public float dashExitSpeed = 950;
        public float dashJumpSpeed = 1600;

        [Header("Ground slam")]
        public float slamSpeed = 2800;
        [Tooltip("Seconds after landing in which a jump bounces")] public float slamBounceTime = 0.2f;
        [Tooltip("Share of the height fallen that a bounce gives back")] public float slamBounceRatio = 0.8f;
        public float slamBounceMaxHeight = 700;

        [Header("Grappling hook")]
        public float grappleRange = 5000;
        public float grappleHookSpeed = 9000;
        public float grapplePullSpeed = 1700;
        public float grapplePullAccel = 7000;
        public float grappleReleaseDistance = 150;

        [Header("Air")]
        public float airAccel = 2200;
        [Tooltip("Hard cap on flat speed, however it's gained")] public float maxSpeed = 2600;
        public float gravity = 1300;
        public float jumpHeight = 110;
        public float coyoteTime = 0.12f;
        public float jumpBufferTime = 0.12f;
        public int airJumps = 1;
        public float airJumpHeight = 90;
        [Range(0, 1)] public float airJumpRedirect = 0.8f;

        [Header("Walls")]
        public float wallRunSpeed = 800;
        public float wallRunAccel = 2000;
        public float wallRunMinSpeed = 300;
        public float wallRunGravity = 300;
        [Tooltip("Fastest a run sinks")] public float wallRunFallSpeed = 30;
        [Tooltip("Upward speed is trimmed to this when a run starts")] public float wallRunRiseSpeed = 250;
        public float wallRunMaxTime = 12;
        public float wallHangMaxTime = 3;
        [Tooltip("Height above ground needed to grab a wall")] public float wallMinHeight = 24;
        public float wallJumpPush = 550;
        [Tooltip("Wall jumps before landing again. Negative = unlimited")] public int wallJumps = -1;
        public float wallHopHeight = 64;

        [Header("Terrain")]
        public float maxSlope = 45;
        public float stepHeight = 18;

        public float JumpSpeed => LaunchSpeed(gravity, jumpHeight);
        public float AirJumpSpeed => LaunchSpeed(gravity, airJumpHeight);
        public float WallHopSpeed => LaunchSpeed(wallRunGravity, wallHopHeight);
        public int WallJumpsPerAirtime => wallJumps < 0 ? int.MaxValue : wallJumps;
        public float MinGroundNormalY => Mathf.Cos(maxSlope * Mathf.Deg2Rad);

        /// Launch speed that reaches `height` (v² = 2gh).
        public static float LaunchSpeed(float gravity, float height) => Mathf.Sqrt(Mathf.Max(2 * gravity * height, 0));
    }
}
