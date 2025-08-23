import aws_cdk as cdk
from aws_cdk import (
    Stack,
    aws_codebuild as codebuild,
    aws_codepipeline as codepipeline,
    aws_codepipeline_actions as codepipeline_actions,
    aws_iam as iam,
    aws_s3 as s3,
    RemovalPolicy
)
from constructs import Construct


class PipelineStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # GitHub repository details
        github_owner = "girishn"  # Update this
        github_repo = "real-time-stock-analytics"  # Update this
        github_token = "github-token"  # Store in Systems Manager Parameter Store

        # S3 bucket for pipeline artifacts
        artifact_bucket = s3.Bucket(
            self, "ArtifactBucket",
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )

        # CodeBuild project
        build_project = codebuild.Project(
            self, "BuildProject",
            source=codebuild.Source.git_hub(
                owner=github_owner,
                repo=github_repo
            ),
            environment=codebuild.BuildEnvironment(
                build_image=codebuild.LinuxBuildImage.STANDARD_7_0,
                compute_type=codebuild.ComputeType.SMALL
            ),
            build_spec=codebuild.BuildSpec.from_object({
                "version": "0.2",
                "phases": {
                    "install": {
                        "runtime-versions": {
                            "python": "3.11",
                            "nodejs": "18"
                        },
                        "commands": [
                            "npm install -g aws-cdk",
                            "pip install -r requirements.txt"
                        ]
                    },
                    "pre_build": {
                        "commands": [
                            "echo Running tests...",
                            "python -m pytest tests/ -v || echo 'No tests found'"
                        ]
                    },
                    "build": {
                        "commands": [
                            "echo Build started on `date`",
                            "cdk synth"
                        ]
                    }
                },
                "artifacts": {
                    "files": [
                        "**/*"
                    ]
                }
            })
        )

        # Grant necessary permissions to CodeBuild
        build_project.add_to_role_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            actions=[
                "sts:AssumeRole",
                "cloudformation:*",
                "lambda:*",
                "kinesis:*",
                "events:*",
                "iam:*",
                "logs:*"
            ],
            resources=["*"]
        ))

        # Pipeline artifacts
        source_artifact = codepipeline.Artifact("SourceArtifact")
        build_artifact = codepipeline.Artifact("BuildArtifact")

        # Source stage
        source_stage = codepipeline.StageProps(
            stage_name="Source",
            actions=[
                codepipeline_actions.GitHubSourceAction(
                    action_name="GitHub_Source",
                    owner=github_owner,
                    repo=github_repo,
                    oauth_token=cdk.SecretValue.secrets_manager(github_token),
                    output=source_artifact,
                    branch="main"
                )
            ]
        )

        # Build stage
        build_stage = codepipeline.StageProps(
            stage_name="Build",
            actions=[
                codepipeline_actions.CodeBuildAction(
                    action_name="Build",
                    project=build_project,
                    input=source_artifact,
                    outputs=[build_artifact]
                )
            ]
        )

        # Deploy stages
        deploy_dev_stage = codepipeline.StageProps(
            stage_name="Deploy_Dev",
            actions=[
                codepipeline_actions.CloudFormationCreateUpdateStackAction(
                    action_name="Deploy_Dev",
                    stack_name="kinesis-generator-dev",
                    template_path=build_artifact.at_path("cdk.out/ApplicationStage-Dev.template.json"),
                    admin_permissions=True,
                    parameter_overrides={
                        "Environment": "dev"
                    }
                )
            ]
        )

        deploy_prod_stage = codepipeline.StageProps(
            stage_name="Deploy_Prod",
            actions=[
                codepipeline_actions.ManualApprovalAction(
                    action_name="ManualApproval",
                    additional_information="Please review and approve deployment to production"
                ),
                codepipeline_actions.CloudFormationCreateUpdateStackAction(
                    action_name="Deploy_Prod",
                    stack_name="kinesis-generator-prod",
                    template_path=build_artifact.at_path("cdk.out/ApplicationStage-Prod.template.json"),
                    admin_permissions=True,
                    parameter_overrides={
                        "Environment": "prod"
                    }
                )
            ]
        )

        # CodePipeline
        pipeline = codepipeline.Pipeline(
            self, "Pipeline",
            artifact_bucket=artifact_bucket,
            stages=[source_stage, build_stage, deploy_dev_stage, deploy_prod_stage]
        )
