from aws_cdk import (
    Stack,
    Duration,
    aws_lambda as _lambda,
    aws_iam as iam,
    aws_events as events,
    aws_events_targets as targets,
    aws_logs as logs,
    aws_kinesis as kinesis,
    aws_sqs as sqs,
    RemovalPolicy
)
from constructs import Construct


class LambdaStack(Stack):
    def __init__(self, scope: Construct, construct_id: str,
                 kinesis_stream: kinesis.Stream, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Lambda function
        self.lambda_function = _lambda.Function(
            self, "DataGeneratorFunction",
            runtime=_lambda.Runtime.PYTHON_3_11,
            code=_lambda.Code.from_asset("lambda"),
            handler="handler.lambda_handler",
            function_name="kinesis-data-generator",
            timeout=Duration.seconds(60),
            memory_size=256,
            environment={
                "KINESIS_STREAM_NAME": kinesis_stream.stream_name,
                "BATCH_SIZE": "10"
            },
            log_retention=logs.RetentionDays.ONE_WEEK
        )