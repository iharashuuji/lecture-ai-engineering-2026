# 1. 既存の集合（過去の検索結果が既に入っている状態）
retrieved = {
    ("Math_01", 3),
    ("Math_01", 5)
}

# 2. 新しくAPI等から受け取ったデータ（payload）
payload = {
    "status": "success",
    "results": [
        {"lecture": "Math_01", "page": 5, "score": 0.95},  # 既存と重複
        {"lecture": "Physics_02", "page": 12, "score": 0.88}, # 新規
        {"lecture": "Physics_02", "page": 12, "score": 0.85}  # 今回のデータ内で重複
    ]
}

# 3. 対象の処理を実行
retrieved |= {(hit["lecture"], hit["page"]) for hit in payload.get("results", [])}

# 4. 結果の確認
print(retrieved)