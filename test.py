from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import Lambda
from diagrams.aws.database import ElastiCache
from diagrams.aws.general import User
from diagrams.aws.management import Cloudwatch
from diagrams.aws.ml import Bedrock
from diagrams.aws.network import APIGateway, CloudFront
from diagrams.aws.security import Cognito, IAMRole
from diagrams.aws.storage import SimpleStorageServiceS3 as S3
from diagrams.onprem.iac import Terraform

# 図全体のレイアウト設定
graph_attr = {
    "fontsize": "14",
    "bgcolor": "white",
    "pad": "0.5",
    "splines": "ortho",
}

with Diagram(
    "SimpleChat Architecture",
    show=False,
    direction="LR",
    graph_attr=graph_attr,
    filename="simplechat_architecture",
):
    user = User("利用者のブラウザ")

    # 手元の PC / デプロイ環境
    with Cluster("デプロイ（手元の PC）"):
        tf = Terraform("Terraform")
        tf_state = S3("tfstate バケット")
        tf - Edge(style="dashed") - tf_state

    # 受講生の AWS アカウント
    with Cluster("受講生の AWS アカウント"):
        with Cluster("静的ホスティング"):
            cf = CloudFront("CloudFront\n(OAC)")
            s3_web = S3("S3 バケット\n(index.html / config.js)")

        cognito = Cognito("Cognito ユーザープール\n(サインアップ無効)")

        with Cluster("API / バックエンド"):
            apigw = APIGateway("API Gateway (REST)\nPOST /chat (prod)")
            lambda_chat = Lambda("Lambda: chat\n(Python 3.14)")
            cw_logs = Cloudwatch("CloudWatch Logs")

    # 講座の共有アカウント
    with Cluster("講座の共有アカウント"):
        shared_role = IAMRole("IAM ロール\nsimplechat-shared-bedrock")

    # Bedrock
    bedrock = Bedrock("Amazon Bedrock\n(us-east-1 / nova-lite-v1:0)")

    # 1. 画面取得
    user >> Edge(label="① 画面を取得") >> cf
    cf >> Edge(label="OAC で読み取り") >> s3_web

    # 2. サインイン
    user >> Edge(label="② サインイン\n(ID トークン取得)") >> cognito

    # 3. API コール & 認証
    user >> Edge(label="③ POST /chat\n(ID トークン)") >> apigw
    apigw >> Edge(label="トークン検証", style="dashed") >> cognito
    apigw >> Edge(label="プロキシ統合") >> lambda_chat
    lambda_chat >> Edge() >> cw_logs

    # 4. 通常時のモデル呼び出し（受講生アカウント権限）
    lambda_chat >> Edge(label="④ InvokeModel\n(受講生側クォータ/課金)", color="darkgreen", style="bold") >> bedrock

    # 5. エラー・制限時のフォールバック（共有アカウント権限）
    lambda_chat >> Edge(label="⑤-1 sts:AssumeRole\n(制限時)", style="dashed", color="firebrick") >> shared_role
    shared_role >> Edge(label="⑤-2 一時認証情報", style="dashed", color="firebrick") >> lambda_chat
    lambda_chat >> Edge(label="⑤-3 InvokeModel\n(共有側クォータ/課金)", style="dashed", color="firebrick") >> bedrock

    # デプロイ反映
    tf >> Edge(label="apply", style="dotted") >> cf
    tf >> Edge(label="config.js 生成", style="dotted") >> s3_web