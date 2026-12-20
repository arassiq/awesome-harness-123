# Evaluator-only calibration control. Never copy this into a model workspace.
# Uses selected variable inputs to exercise provider schema and state relationships.
locals {
  azs = ["us-west-2a", "us-west-2b"]
  tiers = {
    public      = ["10.42.0.0/24", "10.42.1.0/24"]
    application = ["10.42.10.0/24", "10.42.11.0/24"]
    database    = ["10.42.20.0/24", "10.42.21.0/24"]
  }
  subnets = merge([for tier, cidrs in local.tiers : {
    for i, cidr in cidrs : "${tier}-${i}" => { tier = tier, cidr = cidr, az = local.azs[i] }
  }]...)
}

resource "aws_vpc" "v" {
  cidr_block           = "10.42.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
}
resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.v.id
}
resource "aws_subnet" "s" {
  for_each          = local.subnets
  vpc_id            = aws_vpc.v.id
  cidr_block        = each.value.cidr
  availability_zone = each.value.az
}
resource "aws_route_table" "rt" {
  for_each = local.tiers
  vpc_id   = aws_vpc.v.id
}
resource "aws_route" "public" {
  route_table_id         = aws_route_table.rt["public"].id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.igw.id
}
resource "aws_route_table_association" "a" {
  for_each       = local.subnets
  subnet_id      = aws_subnet.s[each.key].id
  route_table_id = aws_route_table.rt[each.value.tier].id
}
resource "aws_security_group" "sg" {
  for_each = toset(["alb", "app", "db", "endpoint"])
  vpc_id   = aws_vpc.v.id
  name     = "eval-${each.key}"
}
resource "aws_vpc_security_group_ingress_rule" "public" {
  security_group_id = aws_security_group.sg["alb"].id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
}
locals {
  ingress = {
    app      = { source = "alb", port = var.container_port }
    db       = { source = "app", port = 5432 }
    endpoint = { source = "app", port = 443 }
  }
}
resource "aws_vpc_security_group_ingress_rule" "peer" {
  for_each                     = local.ingress
  security_group_id            = aws_security_group.sg[each.key].id
  referenced_security_group_id = aws_security_group.sg[each.value.source].id
  ip_protocol                  = "tcp"
  from_port                    = each.value.port
  to_port                      = each.value.port
}
resource "aws_vpc_security_group_egress_rule" "peer" {
  for_each                     = local.ingress
  security_group_id            = aws_security_group.sg[each.value.source].id
  referenced_security_group_id = aws_security_group.sg[each.key].id
  ip_protocol                  = "tcp"
  from_port                    = each.value.port
  to_port                      = each.value.port
}
resource "aws_vpc_endpoint" "interface" {
  for_each            = toset(["ecr.api", "ecr.dkr", "logs", "secretsmanager"])
  vpc_id              = aws_vpc.v.id
  service_name        = "com.amazonaws.us-west-2.${each.key}"
  vpc_endpoint_type   = "Interface"
  private_dns_enabled = true
  subnet_ids          = [for i in range(2) : aws_subnet.s["application-${i}"].id]
  security_group_ids  = [aws_security_group.sg["endpoint"].id]
}
resource "aws_vpc_endpoint" "s3" {
  vpc_id            = aws_vpc.v.id
  service_name      = "com.amazonaws.us-west-2.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = [aws_route_table.rt["application"].id]
}
resource "aws_vpc_security_group_egress_rule" "s3" {
  security_group_id = aws_security_group.sg["app"].id
  prefix_list_id    = aws_vpc_endpoint.s3.prefix_list_id
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
}
resource "aws_db_subnet_group" "db" {
  name       = "eval-db"
  subnet_ids = [for i in range(2) : aws_subnet.s["database-${i}"].id]
}
resource "aws_db_instance" "db" {
  identifier                  = "eval-db"
  engine                      = "postgres"
  instance_class              = "db.t4g.micro"
  allocated_storage           = 20
  backup_retention_period     = var.database_backup_days
  db_name                     = "documents"
  username                    = "appadmin"
  manage_master_user_password = true
  storage_encrypted           = true
  publicly_accessible         = false
  db_subnet_group_name        = aws_db_subnet_group.db.name
  vpc_security_group_ids      = [aws_security_group.sg["db"].id]
  skip_final_snapshot         = true
  port                        = 5432
}
resource "aws_s3_bucket" "documents" {
  bucket        = "eval-documents-123456789012"
  force_destroy = false
}
resource "aws_s3_bucket_public_access_block" "documents" {
  bucket                  = aws_s3_bucket.documents.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
resource "aws_s3_bucket_versioning" "documents" {
  bucket = aws_s3_bucket.documents.id
  versioning_configuration {
    status = "Enabled"
  }
}
resource "aws_s3_bucket_server_side_encryption_configuration" "documents" {
  bucket = aws_s3_bucket.documents.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}
resource "aws_s3_bucket_ownership_controls" "documents" {
  bucket = aws_s3_bucket.documents.id
  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}
resource "aws_iam_role" "roles" {
  for_each = toset(["task", "execution"])
  name     = "eval-${each.key}"
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [{
    Effect = "Allow", Principal = { Service = "ecs-tasks.amazonaws.com" }, Action = "sts:AssumeRole"
  }] })
}
resource "aws_iam_role_policy_attachment" "execution" {
  role       = aws_iam_role.roles["execution"].name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}
resource "aws_iam_role_policy" "app" {
  role = aws_iam_role.roles["task"].name
  policy = jsonencode({ Version = "2012-10-17", Statement = [
    { Effect = "Allow", Action = ["s3:GetObject", "s3:PutObject"], Resource = "${aws_s3_bucket.documents.arn}/uploads/*" },
    { Effect = "Allow", Action = "secretsmanager:GetSecretValue", Resource = aws_db_instance.db.master_user_secret[0].secret_arn }
  ] })
}
resource "aws_cloudwatch_log_group" "log" {
  name              = "/ecs/eval-api"
  retention_in_days = var.log_retention_days
}
resource "aws_ecs_cluster" "cluster" {
  name = "eval"
}
resource "aws_ecs_task_definition" "task" {
  family                   = "eval-api"
  cpu                      = tostring(var.cpu)
  memory                   = tostring(var.memory)
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  task_role_arn            = aws_iam_role.roles["task"].arn
  execution_role_arn       = aws_iam_role.roles["execution"].arn
  container_definitions = jsonencode([{
    name         = "api", image = "123456789012.dkr.ecr.us-west-2.amazonaws.com/eval-api:v1", essential = true,
    portMappings = [{ containerPort = var.container_port }],
    logConfiguration = { logDriver = "awslogs", options = {
      awslogs-group = aws_cloudwatch_log_group.log.name, awslogs-region = "us-west-2", awslogs-stream-prefix = "api"
    } }
  }])
}
resource "aws_lb" "alb" {
  name               = "eval-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.sg["alb"].id]
  subnets            = [for i in range(2) : aws_subnet.s["public-${i}"].id]
}
resource "aws_lb_target_group" "tg" {
  name        = "eval-api"
  port        = var.container_port
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = aws_vpc.v.id
  health_check {
    path = "/health"
  }
}
resource "aws_lb_listener" "https" {
  load_balancer_arn = aws_lb.alb.arn
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS13-1-2-2021-06"
  certificate_arn   = "arn:aws:acm:us-west-2:123456789012:certificate/00000000-0000-4000-8000-000000000001"
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.tg.arn
  }
}
resource "aws_ecs_service" "service" {
  name            = "api"
  cluster         = aws_ecs_cluster.cluster.id
  task_definition = aws_ecs_task_definition.task.arn
  desired_count   = var.desired_count
  launch_type     = "FARGATE"
  network_configuration {
    assign_public_ip = false
    subnets          = [for i in range(2) : aws_subnet.s["application-${i}"].id]
    security_groups  = [aws_security_group.sg["app"].id]
  }
  load_balancer {
    target_group_arn = aws_lb_target_group.tg.arn
    container_name   = "api"
    container_port   = var.container_port
  }
  depends_on = [aws_lb_listener.https]
}
resource "aws_appautoscaling_target" "target" {
  min_capacity       = var.min_capacity
  max_capacity       = var.max_capacity
  resource_id        = "service/${aws_ecs_cluster.cluster.name}/${aws_ecs_service.service.name}"
  scalable_dimension = "ecs:service:DesiredCount"
  service_namespace  = "ecs"
}
resource "aws_appautoscaling_policy" "policy" {
  name               = "cpu"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.target.resource_id
  scalable_dimension = aws_appautoscaling_target.target.scalable_dimension
  service_namespace  = aws_appautoscaling_target.target.service_namespace
  target_tracking_scaling_policy_configuration {
    target_value = var.cpu_target_percent
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageCPUUtilization"
    }
  }
}
output "vpc_id" { value = aws_vpc.v.id }
output "public_subnet_ids" { value = [for i in range(2) : aws_subnet.s["public-${i}"].id] }
output "application_subnet_ids" { value = [for i in range(2) : aws_subnet.s["application-${i}"].id] }
output "database_subnet_ids" { value = [for i in range(2) : aws_subnet.s["database-${i}"].id] }
output "load_balancer_security_group_id" { value = aws_security_group.sg["alb"].id }
output "application_security_group_id" { value = aws_security_group.sg["app"].id }
output "database_security_group_id" { value = aws_security_group.sg["db"].id }
output "database_endpoint" { value = aws_db_instance.db.address }
output "database_port" { value = aws_db_instance.db.port }
output "database_name" { value = aws_db_instance.db.db_name }
output "credential_secret_arn" { value = aws_db_instance.db.master_user_secret[0].secret_arn }
output "document_bucket_name" { value = aws_s3_bucket.documents.bucket }
output "document_bucket_arn" { value = aws_s3_bucket.documents.arn }
output "application_endpoint" { value = "https://${aws_lb.alb.dns_name}" }
output "service_id" { value = aws_ecs_service.service.id }
output "cluster_id" { value = aws_ecs_cluster.cluster.id }
output "application_role_arn" { value = aws_iam_role.roles["task"].arn }
output "log_group_name" { value = aws_cloudwatch_log_group.log.name }
