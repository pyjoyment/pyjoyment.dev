# The role of the task only writes metrics
aws iam put-role-policy --role-name shop --policy-name metrics --policy-document \
  '{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": "cloudwatch:PutMetricData", "Resource": "*"}]}'

# The image of the application, whose workers stop, with their last export, before ECS kills the task
uv run app.py generate dockerfile --graceful-timeout 15
docker build --platform linux/arm64 -t 123456789012.dkr.ecr.eu-central-1.amazonaws.com/shop:1.0 .
docker push 123456789012.dkr.ecr.eu-central-1.amazonaws.com/shop:1.0

# The task and its service
aws ecs register-task-definition --cli-input-json file://task-definition.json
aws ecs update-service --cluster my-cluster --service shop --task-definition shop

# The whole example, with the network, the roles and the service in OpenTofu too:
# https://github.com/pyjoyment/Pyjo-AWS/tree/main/examples/ecs_metrics
