import json
import boto3
import os
import uuid
import datetime
from typing import Dict, Any
import logging

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize Kinesis client
kinesis_client = boto3.client('kinesis')


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Lambda handler that generates sample data and sends to Kinesis
    """
    stream_name = os.environ['KINESIS_STREAM_NAME']
    batch_size = int(os.environ.get('BATCH_SIZE', '10'))

    try:
        records = []

        # Generate sample records
        for i in range(batch_size):
            record_data = {
                'id': str(uuid.uuid4()),
                'timestamp': datetime.datetime.now(datetime.UTC).isoformat(),
                'temperature': 20 + (i % 30),  # Sample data
                'humidity': 40 + (i % 40),
                'location': f'sensor-{i % 5}',
                'batch_id': str(uuid.uuid4())
            }

            records.append({
                'Data': json.dumps(record_data),
                'PartitionKey': record_data['location']
            })

        # Send records to Kinesis
        response = kinesis_client.put_records(
            Records=records,
            StreamName=stream_name
        )

        # Check for failed records
        failed_records = response.get('FailedRecordCount', 0)
        if failed_records > 0:
            logger.warning(f"Failed to put {failed_records} records")

        logger.info(f"Successfully sent {len(records) - failed_records} records to {stream_name}")

        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': f'Sent {len(records) - failed_records} records',
                'failed_records': failed_records
            })
        }

    except Exception as e:
        logger.error(f"Error sending records to Kinesis: {str(e)}")
        raise
