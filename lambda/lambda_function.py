import os
import json
from typing import Any
from datetime import datetime, timezone, timedelta

import boto3
from aws_durable_execution_sdk_python.config import Duration
from aws_durable_execution_sdk_python import DurableContext, StepContext, durable_step, durable_execution


@durable_step
def extract_disconnection_info(step_context: StepContext, event: dict[str, Any]) -> tuple[str, bool, int]:
    """
    IoT Thing 切断イベントから情報を抽出する

    Parameters
    ----------
    step_context : StepContext
        StepContext
    event : dict[str, Any]
        IoT Thing の Device Shadow (connected: false) 更新時のイベントデータ

    Returns
    -------
    tuple[str, bool, int]
        IoT Thing 名、接続状態、接続状態変更タイムスタンプのタプル
    """
    thing_name: str = event["thingName"]
    is_connected: bool = event["connected"]
    timestamp: int = event["timestamp"]
    step_context.logger.info(f"Thing Name: {thing_name} の IoT Thing が切断されました。\n5分後に該当の IoT Thing の接続状態を確認します。")
    return thing_name, is_connected, timestamp


@durable_step
def verify_and_notify_disconnection(step_context: StepContext, thing_name: str, event_timestamp: int) -> None:
    """
    IoT Thing の接続状態を検証し、切断が継続している場合に SNS 通知を送信する

    Parameters
    ----------
    step_context : StepContext
        StepContext
    thing_name : str
        IoT Thing 名
    event_timestamp : int
        イベント発生時の接続状態変更タイムスタンプ

    Returns
    -------
    None
    """
    def get_device_shadow(thing_name: str) -> dict[str, Any]:
        """
        Device Shadow を取得する

        Parameters
        ----------
        thing_name : str
            IoT Thing 名

        Returns
        -------
        dict[str, Any]
            取得した Device Shadow のデータ
        """
        iot_data_client = boto3.client('iot-data')
        response: dict = iot_data_client.get_thing_shadow(thingName=thing_name)
        shadow: str = response['payload'].read().decode('utf-8')
        return json.loads(shadow)

    def send_sns_notification(message: str) -> None:
        """
        SNS 通知を送信する

        Parameters
        ----------
        message : str
            送信するメッセージ内容

        Returns
        -------
        None
        """
        sns_client = boto3.client('sns')
        topic_arn: str = os.environ['SNS_TOPIC_ARN']

        sns_client.publish(
            TopicArn=topic_arn,
            Subject='IoT Thing 切断通知',
            Message=message
        )

    # 現在の Device Shadow を取得
    shadow: dict[str, Any] = get_device_shadow(thing_name)

    # Device Shadow から接続状態とその timestamp を取得
    current_timestamp: int = shadow["metadata"]["reported"]["connected"]["timestamp"]
    is_currently_connected: bool = shadow["state"]["reported"]["connected"]

    # timestamp を JST (日本標準時)に変換
    last_change_datetime: datetime = datetime.fromtimestamp(current_timestamp, tz=timezone(timedelta(hours=9)))
    last_change_time_str: str = last_change_datetime.strftime('%Y年%m月%d日 %H時%M分')

    # 取得した Device Shadow 及びトリガー時の timestamp を元に通知を実施
    if is_currently_connected is True:
        step_context.logger.info(f"{last_change_time_str} に Thing Name: {thing_name} は IoT Core に接続されているため通知しません。")
    elif current_timestamp != event_timestamp:
        step_context.logger.info(f"Thing Name: {thing_name} はトリガー以降の {last_change_time_str} に接続状態が変更されているため通知をスキップします。")
    elif is_currently_connected is False:
        send_sns_notification(f"{last_change_time_str}より Thing Name: {thing_name} は IoT Core に接続されていない状態が継続しています。")
        step_context.logger.info(f"{last_change_time_str}より Thing Name: {thing_name} は IoT Core に接続されていない状態が継続しているため通知を送信しました。")


@durable_execution
def lambda_handler(event: dict[str, Any], context: DurableContext) -> None:
    """
    lambda handler

    Parameters
    ----------
    event : dict[str, Any]
        Iot thing の Device Shadow (connected: false) 更新時のイベントデータ
    context : DurableContext
        DurableContext

    Returns
    -------
    None
    """
    thing_name: str
    timestamp: int

    thing_name, _, timestamp = context.step(extract_disconnection_info(event))
    context.wait(Duration.from_minutes(5))
    context.step(verify_and_notify_disconnection(thing_name, timestamp))
