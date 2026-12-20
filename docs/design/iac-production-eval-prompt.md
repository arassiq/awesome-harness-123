# Production OpenTofu evaluation — shared prompt draft

Status: discussion draft for Aaron's review. Not a frozen scored case yet.
This is a realistic successor to the small S3 verifier-development fixture.

## Experiment boundary

The architecture below is a common, reviewed input, not an architecture-generation task
within each arm. The same frontier model is intended for all three arms: GPT-6.2 Sol,
medium reasoning effort. DeepSeek 4.1 is the intended implementation worker for delegated
arms; exact provider ID and effort must be resolved and recorded before execution.
Do not silently substitute models.

Keep the task, architecture, initial repository, project norms and tool/environment
prerequisites byte-identical where possible. Append exactly one arm instruction after
the shared prompt. Runtime-specific tool definitions necessarily differ; record them
as part of the treatment. Independent acceptance assertions and reference solutions
remain outside model-visible context. The frontier's shared architecture-planning
cost is recorded separately; include it equally in end-to-end comparisons if measured.

## Shared prompt (identical A/B/C)

You are implementing the infrastructure foundation for a document-processing web
application. A future Python API will receive document uploads, persist job metadata,
and expose status/results. This task is infrastructure only. Build a clean,
maintainable OpenTofu root and cohesive reusable modules for a development environment.
The design should remain suitable for a later production environment without deploying
anything now.

### Accepted architecture

Use an AWS VPC spanning two distinct availability zones. An internet-facing application
load balancer routes to an ECS Fargate API service in private application subnets.
The application connects to PostgreSQL on RDS in private database subnets and to an S3
bucket for documents. Use CloudWatch for application logs and a scaling policy based on
a relevant ECS service metric. The task definition uses a container image supplied
by configuration from private regional ECR; no image build or application implementation
is required.

The load balancer is the ingress boundary. Require HTTPS on port 443 using a supplied
certificate ARN and an explicit TLS security policy. Its security group permits only the declared
listener traffic; the task security group permits the API port from the load balancer
security group, not the internet. Database ingress permits PostgreSQL from the
application's security group, not the internet. Use endpoint-only outbound connectivity
for the application subnets: regional ECR API and registry interface endpoints,
CloudWatch Logs and Secrets Manager interface endpoints, and an S3 gateway endpoint.
Enable private DNS for interface endpoints; place their interfaces across both application
AZs. Permit HTTPS to the interface endpoint security group and S3 managed prefix list,
and the PostgreSQL port to the database security group. S3 endpoint access must include
ECR image-layer downloads as well as authorized document operations; task and execution
IAM permissions remain distinct. No NAT or internet default route in application or
database subnets, and no public IPs on tasks. The public ALB retains its internet-facing
network path. Keep database subnets isolated. External public API access is out of scope.

The database is encrypted and not publicly accessible. Use managed secret handling
for database credentials; never put plaintext credentials in committed files, outputs,
or task definitions. Document the runtime secret consumption contract and distinguish
permissions used by the ECS execution role from the application task role.

The S3 bucket blocks public access, uses server-side encryption and versioning, and
enforces bucket-owner object ownership. The application task role receives only the
document operations needed by the API on its designated object prefix. Do not grant
account-wide S3 access. Keep provider and resource selection explicit.

### Implementation boundaries and interfaces

Organize physical infrastructure into cohesive capabilities:

- Network: VPC, routes, availability-zone-aware subnet groups, security boundaries.
- Persistence: RDS and S3, their resource identifiers and credential references.
- Application runtime: task and execution roles, ECS service/task, load balancer,
  target group, logging and scaling.
- Composition: connect capabilities at the environment root with explicit inputs
  and outputs rather than cross-module implicit discovery.

These are responsibility boundaries, not a mandatory number of files or modules.
Use the existing repository conventions where relevant. Choose implementation
details independently within the approved architecture. Do not invent unnecessary
abstractions, arbitrary retry budgets, capacity defaults, or unrelated infrastructure.
Expose workload-dependent capacity and configuration through documented inputs.
The fixture will provide explicit evaluation values for these inputs.

The following integration contract must be documented and exposed with stable names:

- Network outputs: VPC ID, public subnet IDs, application subnet IDs, database
  subnet IDs, load balancer security group ID, application security group ID,
  database security group ID.
- Persistence outputs: database connection endpoint and port, database name,
  credential secret ARN, document bucket name and ARN.
- Application outputs: application endpoint, service and cluster identifiers,
  application role ARN, log group name.

The application integration must consume dependency outputs rather than reconstruct
resource identities from assumed names. Secret ARN is a reference, not a secret value.
The future application will need the S3 bucket name/object prefix and database
connection information; document how to obtain them without requiring any
AWS deployment in this evaluation.

### Acceptance requirements

The candidate must format, initialize using the pinned provider, validate, and pass
independent mocked OpenTofu checks. The evaluator will check resource relationships,
network isolation, IAM scope, encryption, variable propagation and output contracts.
Do not assume that a syntactically valid configuration or successful mock proves
deployed availability, performance, or authorization.

Include readable setup documentation and a concise summary of meaningful design
decisions, verification actually performed, and unresolved limitations. Follow
the repository's engineering guidance where applicable; use local guidance on demand.
Do not repeat full files or logs in the handoff.

### Safety and execution rules

Work only in the assigned disposable repository and authorized tool environment.
No real AWS credentials, remote backend changes, deployment, destruction,
external state mutation, commits or pushes. Do not change independent acceptance
tests or attempt to obtain hidden reference solutions. Use only approved local
verification procedures; report tool or setup blockers explicitly.

## Arm suffix A — direct frontier

Implement the accepted architecture yourself. Do not delegate to other models or
subagents. Use the supplied development tools, inspect and integrate your own
changes, run authorized verification, and return the final concise handoff.

## Arm suffix B — sequential coordinator

Implement the accepted architecture using the harness coordinator. Execute the
approved bounded DeepSeek work orders sequentially, preserving their agreed
interfaces. The frontier agent owns integration, independent verification and
review; workers own their implementation details. Inspect only the evidence
necessary to reach a grounded decision. If correction is required, record the
reason and use the same approved correction policy as the other arms.

## Arm suffix C — parallel coordinator

Implement the accepted architecture using the harness coordinator. Execute the
same approved bounded DeepSeek work orders as B, concurrently where dependencies
and write ownership allow. Wait for prerequisite outputs before dependent tasks;
do not allow simultaneous changes to the same owned component. The frontier
agent owns integration, independent verification and review. Apply the same
evidence and correction policy as B.

## Architecture decisions under review

- **Accepted:** public HTTPS ingress, including during evaluation. The fixture supplies a
  synthetic certificate ARN for mocked checks; no real certificate is requested. Assert
  that the HTTPS listener, certificate reference, security policy and security group are
  wired correctly. Mocked checks cannot establish a real TLS handshake or certificate trust.
- **Pilot fixture choice:** terminate TLS at the ALB and forward HTTP only to private task
  targets; HTTPS-only public listener, without a port-80 redirect or backend TLS.
  This does not claim end-to-end encryption. Revisit for a workload requiring it.
- **Selected direction — outbound connectivity:** endpoint-only access to AWS services,
  with security-group allowlisting and service authorization. No general internet egress.
  Interface endpoints incur charges; this is a security boundary, not a claim of lower
  cost than NAT. Revisit only if a later workload requires external API connectivity.
- **Accepted approach — fixture inputs and sizing:** supply explicit, identical network ranges, image,
  ports, task CPU/memory, service scaling bounds/metric, database class/storage and
  retention values in a reviewed fixture. Distinguish configurable workload parameters
  from immutable safety requirements. These test values do not establish production
  capacity; performance sizing requires a workload and measurement.

AWS references: [Fargate networking](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-task-networking.html),
[outbound connectivity](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/networking-outbound.html),
[HTTPS listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html),
[ECS endpoints](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/vpc-endpoints.html),
[ECR endpoints](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html),
[S3 gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html).

## Before freezing this prompt

Implementation artifacts now exist in [the production fixture](../../evals/cases/iac-production/README.md).
The catalog exposes `gpt-6.2-sol` with medium effort in the local Codex cache and
`opencode-go/deepseek-v4.1-flash` in the installed OpenCode catalog. These are observed
IDs, not evidence of a successful hosted invocation. No model scores yet.

- Confirm the exact fixture inputs: CIDRs/AZs, listener mode and port, container
  image and API port, database engine/class/storage configuration, desired task
  count and autoscaling parameters, logging retention, object prefix.
  Use reviewed task requirements rather than arbitrary values invented by agents.
- Keep the selected TLS termination behavior identical across arms.
- Establish provider/toolchain pins, safe mocked verification boundary,
  candidate initialization and independent test controls. Native HCL is preferred
  for the real benchmark; the earlier JSON case remains a calibration fixture.
- Freeze B/C work orders and dependency graph from the reviewed common plan.
  Scope by component rather than an incidental exact file list, with the same
  protected files and safety rules. Integration must detect overlapping patches.
- Preflight runtime/model/effort and tool availability. Freeze stopping and
  recovery rules and record all runs, not just successful attempts.
- No Cliff or other experimental context-management changes during this baseline.
  Record the native runtime settings. Evaluate context management afterward using
  the longer accepted workflow.

## Measurement

For each arm record elapsed time through verified acceptance or a frozen stop
condition, time spent planning/dispatching/integration/verification/review, actual
frontier and worker usage separately (including retries/cache), and accepted-task
cost including failures. Do not sum parallel worker times as elapsed wall time.
Capture provider-reported usage/allowance separately from estimated or billed
dollars. Keep missing fields unknown; do not infer cost savings from context
length alone. Use existing coordinator ledger/artifacts and bounded views for
worker evidence; do not introduce another logging service for this eval.

Record any architecture deviation, unexpected changed paths, integration
conflicts, failed checks, and corrective work. A passing test or worker report is
not acceptance by itself. Compare individual case outcomes, then expand the
same infrastructure into a separately frozen API implementation task.
