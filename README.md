# sample-aws-iot-thing-connection-down-notifier

AWS Lambda Durable Functions を使用して、
AWS IoT Thing の接続断を一定時間遅延後に評価し、
接続断が継続している場合のみ通知を送信する
AWS SAM のサンプル実装です。

IoT デバイスは一時的なネットワーク断により短時間オフラインになることがありますが、
本サンプルでは Durable Functions の待機機能を利用し、
一定時間経過後に再度接続状態を確認することで、
不要な「オオカミアラート」を防ぎつつ、
真に通知が必要な**接続断が継続している場合に**通知を行う実装のサンプルとなります。

---

This repository provides an AWS SAM sample implementation that uses AWS Lambda Durable Functions to evaluate AWS IoT Thing disconnections after a specified delay and send notifications only if the disconnection persists.

IoT devices may temporarily go offline due to short network interruptions. This sample leverages the wait capability of Durable Functions to re-check the connection status after a defined period, preventing unnecessary “false alerts” while ensuring that notifications are sent only when the disconnection truly persists.

## 背景 / Background

AWS IoT Core では Lifecycle Events を利用することで
IoT デバイスの接続断をリアルタイムに検知できます。
しかし、IoT デバイスが自動で再接続を試行する実装の場合、
リアルタイムでの接続断の通知では不要な通知（ノイズ）である場合があります。

本サンプルでは、Device Shadow に保持された接続状態を基に、
一定時間後に接続状態を再確認し、
切断状態が継続している場合のみ通知を送信する仕組みを実装しています。

なお、Device Shadow に接続状態を保持させる仕組みの構築に関しては、以下の記事で解説していますのでご確認ください。

[AWS IoT Core でモノの接続状態をオンデマンドで取得する2つの方法](https://qiita.com/h0uk1st4r/items/e80c2a47766e71974de6)

---

AWS IoT Core allows you to detect IoT device disconnections in real time by using Lifecycle Events. However, when IoT devices are designed to automatically attempt reconnection, real-time disconnection notifications may result in unnecessary alerts (noise).

This sample implements a mechanism that re-checks the connection status after a specified period based on the connection state stored in the Device Shadow, and sends a notification only if the disconnection persists.

For details on how to implement the mechanism for storing connection status in the Device Shadow, please refer to the following article.

[AWS IoT Core でモノの接続状態をオンデマンドで取得する2つの方法](https://qiita.com/h0uk1st4r/items/e80c2a47766e71974de6)

## リポジトリ構成 / Repository Structure

- `lambda/`

  AWS Lambda Durable Functions を使用した
  IoT Thing 接続断遅延通知処理の AWS SAM サンプルコードです。
  IoT Rule からのイベントをトリガーに実行され、
  指定時間待機後に Device Shadow を確認して SNS 通知を送信します。

---

- `lambda/`

  AWS SAM sample implementation of the delayed IoT Thing disconnection notifier
  using Lambda Durable Functions.
  The function is triggered by an IoT Rule event, waits for a specified period,
  re-checks the Device Shadow, and sends an SNS notification if the device is still offline.

## 関連記事 / Related Article
本リポジトリは以下の記事のサンプルコードを格納するために作成しています。
合わせてご確認ください。

[Lambda Durable Functions で「再接続を考慮した」IoT デバイス切断通知を実装する](https://qiita.com/h0uk1st4r/items/691959a4f7aacc08b724)

---

This repository was created to host the sample code for the following article.
Please refer to the article for detailed implementation steps.

[Lambda Durable Functions で「再接続を考慮した」IoT デバイス切断通知を実装する](https://qiita.com/h0uk1st4r/items/691959a4f7aacc08b724)
