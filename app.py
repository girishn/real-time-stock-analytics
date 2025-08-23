#!/usr/bin/env python3
import os
import aws_cdk as cdk
from pipeline.pipeline_stack import PipelineStack
from pipeline.pipeline_stage import ApplicationStage

app = cdk.App()

# Pipeline stack for CI/CD
PipelineStack(app, "PipelineStack",
              env=cdk.Environment(
                  account=os.getenv('CDK_DEFAULT_ACCOUNT'),
                  region=os.getenv('CDK_DEFAULT_REGION')
              )
              )

# Direct deployment stages (for local development)
ApplicationStage(app, "ApplicationStage-Dev",
                 env=cdk.Environment(
                     account=os.getenv('CDK_DEFAULT_ACCOUNT'),
                     region=os.getenv('CDK_DEFAULT_REGION')
                 )
                 )

ApplicationStage(app, "ApplicationStage-Prod",
                 env=cdk.Environment(
                     account=os.getenv('CDK_DEFAULT_ACCOUNT'),
                     region=os.getenv('CDK_DEFAULT_REGION')
                 )
                 )

app.synth()
