from aws_cdk import (
    Stack,
    aws_kinesis as kinesis,
    RemovalPolicy
)
from constructs import Construct


class KinesisStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Create Kinesis Data Stream
        self.data_stream = kinesis.Stream(
            self, "DataStream",
            stream_name="sensor-data-stream",
            shard_count=2,
            encryption=kinesis.StreamEncryption.KMS
        )

        # Set removal policy separately
        self.data_stream.apply_removal_policy(RemovalPolicy.DESTROY)