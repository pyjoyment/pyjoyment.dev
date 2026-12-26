# The ZIP of the function, without Pyjoyment and Pyjo-AWS, which are in the public layer
uv run app.py generate lambda-zip --arch arm64 --runtime python3.15 --function-only --layer-package Pyjo-AWS

# The layer of the Pyjoyment that the command above names, of the runtime and the region of the function
LAYERS=https://github.com/pyjoyment/Pyjoyment-Lambda-Layers/releases/latest/download/layers.json
LAYER=$(uv run --with Pyjoyment python -m Pyjo "g('$LAYERS').json('/pyjoyment-0_7_1-python3_15/eu-central-1')")

# The role of the function has AWSLambdaBasicExecutionRole alone, which writes the log
aws lambda create-function --function-name shop --runtime python3.15 --architectures arm64 \
  --handler app.handler --zip-file fileb://dist/function.zip --layers "$LAYER" \
  --role arn:aws:iam::123456789012:role/shop --environment 'Variables={PYJO_MODE=production}'

# An order, and its line in the log, of which CloudWatch makes the metric shop.orders
aws lambda invoke --function-name shop --cli-binary-format raw-in-base64-out --payload \
  '{"version": "2.0", "rawPath": "/orders", "body": "{\"amount\": 42}", "requestContext": {"http": {"method": "POST"}}}' \
  /dev/stdout
aws logs tail /aws/lambda/shop

# The whole example, with the function in OpenTofu too:
# https://github.com/pyjoyment/Pyjo-AWS/tree/main/examples/lambda_metrics
