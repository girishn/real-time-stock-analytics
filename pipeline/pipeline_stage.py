from aws_cdk import Stage, Environment
from constructs import Construct
from stacks.kinesis_stack import KinesisStack
from stacks.lambda_stack import LambdaStack


class ApplicationStage(Stage):
    def __init__(self, scope: Construct, construct_id: str, **kwargs):
        super().__init__(scope, construct_id, **kwargs)

        # Kinesis stack
        kinesis_stack = KinesisStack(self, "KinesisStack")

        # Lambda stack (depends on Kinesis)
        lambda_stack = LambdaStack(
            self, "LambdaStack",
            kinesis_stream=kinesis_stack.data_stream
        )
