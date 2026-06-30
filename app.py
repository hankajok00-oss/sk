"""
윈도우 도슨트 (Window Docent) — 바르셀로나 → 마르세유 라이브 여정 데모
"""

from __future__ import annotations

import html
import json
import math
from datetime import timedelta

import folium
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from streamlit_folium import st_folium

# ── Theme tokens ──────────────────────────────────────────────────────────────
PRIMARY = "#C85A32"
ACCENT = "#1A5F60"
SECONDARY = "#D1E2D3"
BG = "#FAF8F5"
TEXT = "#2C2C2C"
MUTED = "#6B6B6B"

TOTAL_JOURNEY_MIN = 300
SIM_MINUTES_PER_TICK = 2  # 1 real second ≈ 2 journey minutes

STORY_CODA = (
    " 창밖으로 스쳐 지나가는 풍경은 마치 오래된 여행 필름의 한 장면 같습니다. "
    "버스 안에서도 이곳의 역사와 문화는 생생하게 살아납니다. "
    "윈도우 도슨트가 다음 마을까지 여러분의 귓가에 이야기를 이어갑니다."
)

# ── Mock waypoint data ────────────────────────────────────────────────────────
WAYPOINTS: list[dict] = [
    {
        "id": "barcelona",
        "city_ko": "바르셀로나",
        "city_en": "Barcelona",
        "region": "카탈루냐",
        "lat": 41.3874,
        "lng": 2.1686,
        "image_url": "https://images.unsplash.com/photo-1583422409513-0295c7b3087a?w=800&q=80",
        "eta_from_start": 0,
        "tags": ["#가우디", "#라람블라", "#지중해의진주"],
        "story": (
            "여행자 여러분, 안녕하세요. 윈도우 도슨트가 첫 번째 목적지, "
            "스페인 카탈루냐의 수도 바르셀로나에 도착했습니다. "
            "1992년 올림픽을 통해 세계에 이름을 알린 이 도시는 로마 시대부터 "
            "번영한 항구 도시였습니다. 좁은 골목 사이로 보이는 사그라다 파밀리아는 "
            "안토니오 가우디가 1882년부터 설계를 시작한, 아직도 완공되지 않은 "
            "세계 최대의 건축 현장이기도 합니다. 라람블라 거리를 따라 걸으면 "
            "거리 예술가들의 공연과 꽃 가판대, 카탈루냐 전통 요리인 "
            "파에야와 타파스의 향기가 어우러집니다. "
            "바르셀로나의 역사는 카탈루냐 독립 정신과 밀접하게 연결되어 있습니다. "
            "1714년 스페인 왕정에 패배한 후에도 카탈루냐어와 문화는 끊임없이 "
            "저항과 재생의 서사를 써 내려왔죠. "
            "지금 창밖으로 보이는 지중해의 푸른빛, 그리고 몬주익 언덕 위 "
            "올림픽 유적— 이 모든 것이 바르셀로나가 단순한 관광지가 아니라 "
            "살아 숨 쉬는 역사의 무대임을 증명합니다. "
            "버스 창문 너머로 펼쳐지는 풍경을 즐기시며, "
            "곧 북쪽으로 향하는 여정의 첫 장을 함께 열어 봅시다."
        ),
    },
    {
        "id": "girona",
        "city_ko": "지로나",
        "city_en": "Girona",
        "region": "카탈루냐",
        "lat": 41.9794,
        "lng": 2.8214,
        "image_url": "https://images.unsplash.com/photo-1558642452-9d2a7deb7f62?w=800&q=80",
        "eta_from_start": 45,
        "tags": ["#중세골목", "#온야르", "#게임오브스론"],
        "story": (
            "북쪽으로 45분, 카탈루냐 내륙의 보석 같은 도시 지로나에 "
            "들어섰습니다. 온야르 강을 따라 펼쳐지는 다채로운 "
            "강변 주택들은 지로나의 상징이자, 수세기 동안 예술가들의 "
            "영감이 되어 왔습니다. 좁은 중세 골목길을 걸으면 "
            "바닥에 깔린 로마식 포장도와 고딕 양식의 대성당이 "
            "시간의 층위를 보여 줍니다. "
            "지로나는 BC 1세기 로마인들이 '제루nda'라 이름 붙인 "
            "요새 도시였고, 중세에는 유대인 공동체가 번성하며 "
            "유럽 최대 규모의 유대인 구역 중 하나를 형성했습니다. "
            "최근에는 TV 드라마 '왕좌의 게임' 촬영지로 "
            "세계적인 관심을 받기도 했죠. "
            "대성당의 90단 계단을 오르면 피레네 산맥의 실루엣이 "
            "지평선 너머로 보이고, 그 아래로는 붉은 기와 지붕이 "
            "파노라마처럼 펼쳐집니다. "
            "지로나는 바르셀로나의 화려함과는 다른, "
            "고요하고 깊은 역사의 숨결을 품고 있습니다. "
            "창밖으로 스쳐 지나가는 올리브 숲과 포도밭을 "
            "감상하시며 다음 마을로 향해 봅시다. "
            "지로나의 카탈루냐 요리, 특히 'xiuxo'라 불리는 "
            "달콤한 페이스트리와 현지 와인은 "
            "여행자들에게 잊지 못할 미각의 "
            "추억을 선사합니다."
        ),
    },
    {
        "id": "le_pertuis",
        "city_ko": "르 페르튀",
        "city_en": "Le Pertuis",
        "region": "프로방스-알프-코트다쥐",
        "lat": 43.6950,
        "lng": 5.5020,
        "image_url": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800&q=80",
        "eta_from_start": 90,
        "tags": ["#프로방스", "#라벤더", "#국경마을"],
        "story": (
            "여행 90분째, 프랑스 국경을 넘어 프로방스의 문턱, "
            "르 페르튀에 도착했습니다. 이 작은 마을은 "
            "프로방스-알프-코트다쥐와 오크시냐 사이에 자리한 "
            "국경 마을로, 수백 년간 상인과 여행자들의 "
            "중간 거점 역할을 해 왔습니다. "
            "6월에서 8월 사이, 창밖으로는 보라색 라벤더 밭이 "
            "끝없이 펼쳐지며 프로방스의 향기를 실어 옵니다. "
            "르 페르튀의 역사는 루브론 계곡의 와인 생산과 "
            "밀밭, 그리고 올리브 농장과 깊이 연결되어 있습니다. "
            "중세 시대부터 이 지역은 교역로의 요충지였고, "
            "프랑스와 스페인 사이의 문화적 교류가 "
            "음식, 언어, 건축 양식에 고스란히 남아 있습니다. "
            "마을 광장의 분수대 주변으로는 매주 "
            "지역 농산물 시장이 열리며, "
            "신선한 트뤼플과 프로방스 허브가 "
            "향기를 더합니다. "
            "지금 이 순간, 창밖의 햇살이 황금빛으로 "
            "들판을 물들이고 있습니다. "
            "프로방스의 느긋한 시간 속으로 "
            "함께 빠져 들어 보시죠. "
            "르 페르튀 인근의 루베론 산맥은 "
            "중세 시대부터 순례자와 시인들이 "
            "찾던 영감의 땅이었습니다. "
            "석양이 지면 프로방스의 하늘은 "
            "보랏빛과 금빛으로 물들며, "
            "버스 창가에 스며드는 "
            "따스한 빛을 즐겨 보세요."
        ),
    },
    {
        "id": "carcassonne",
        "city_ko": "카르카손",
        "city_en": "Carcassonne",
        "region": "오크시냐",
        "lat": 43.2128,
        "lng": 2.3536,
        "image_url": "https://images.unsplash.com/photo-1565008576549-57569a49371d?w=800&q=80",
        "eta_from_start": 130,
        "tags": ["#중세성", "#유네스코", "#기사의도시"],
        "story": (
            "130분째, 유네스코 세계문화유산 카르카손에 "
            "도착했습니다. 이 도시는 유럽에서 가장 "
            "잘 보존된 중세 요새 도시 중 하나로, "
            "이중 성벽과 52개의 탑이 하늘을 향해 "
            "우뚝 솟아 있습니다. "
            "기원전 6세기 갈리아인들이 최초로 요새를 세웠고, "
            "로마, 비잔틴, 카를링 제국, "
            "그리고 카타르파의 영향 아래 "
            "수세기에 걸쳐 확장·재건축되었습니다. "
            "1209년부터 시작된 알비十字軍 원정 때 "
            "카타르파 신도들의 마지막 거점이었던 "
            "카르카손은, 그 비극적 역사를 "
            "성벽의 돌마다 간직하고 있습니다. "
            "19세기 바이올레 르 뒤크의 대규모 복원으로 "
            "오늘날 우리가 보는 낭만적 실루엣이 "
            "완성되었죠. "
            "성벽 위를 걸으면 피레네 산맥과 "
            "오드 강이 만나는 풍경이 펼쳐지고, "
            "저녁이면 조명에 비친 성벽이 "
            "마치 동화 속 장면처럼 빛납니다. "
            "카르카손은 시간 여행자를 위한 "
            "프랑스 최고의 무대입니다. "
            "매년 7월 14일 프랑스 국경일에는 "
            "성벽 위에서 불꽃놀이가 펼쳐지고, "
            "중세 재연 행사가 "
            "도시 전체를 축제의 "
            "열기로 가득 채웁니다. "
            "카르카손 와인과 카시스 "
            "리큐르도 빼놓을 수 "
            "없는 지역의 "
            "보물입니다."
        ),
    },
    {
        "id": "narbonne",
        "city_ko": "나르본",
        "city_en": "Narbonne",
        "region": "오크시냐",
        "lat": 43.1843,
        "lng": 3.0037,
        "image_url": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=800&q=80",
        "eta_from_start": 160,
        "tags": ["#로마유적", "#와인", "#운하"],
        "story": (
            "160분, 프랑스 남부의 고대 도시 나르본에 "
            "들어섰습니다. BC 118년, 로마 공화정이 "
            "갈리아 남부에 세운 첫 번째 식민지 도시인 "
            "나르본은 'Narbo Martius'라 불리며 "
            "서부 지중해 무역의 중심지였습니다. "
            "오늘날도 도시 중심부에 로마식 "
            "도로와 유적의 흔적이 남아 있으며, "
            "13세기 성당은 프랑스 남부 고딕 양식의 "
            "걸작으로 꼽힙니다. "
            "나르본은 랑그독 지역 와인의 "
            "수도이기도 합니다. "
            "주변 포도밭에서 생산되는 "
            "코르비에르와 미네르보 와인은 "
            "수천 년의 포도 재배 전통을 "
            "잔에 담고 있죠. "
            "도시를 가로지르는 운하와 "
            "지중해와 연결된 항구는 "
            "중세부터 현대까지 상업의 "
            "맥박을 뛰게 했습니다. "
            "창밖으로 보이는 평야와 "
            "멀리 보이는 지중해의 수평선— "
            "나르본은 고대와 현대가 "
            "조용히 공존하는 도시입니다. "
            "도시 북쪽의 클라페르 산맥과 "
            "남쪽의 지중해 사이에 자리한 "
            "나르본은 사계절 내내 "
            "온화한 기후로 포도원과 "
            "올리브 농장을 풍요롭게 "
            "키워 왔습니다. "
            "매주 일요일 열리는 "
            "나르본 시장에서는 "
            "지역 치즈와 해산물, "
            "수공예품을 만나볼 "
            "수 있습니다."
        ),
    },
    {
        "id": "montpellier",
        "city_ko": "몽펠리에",
        "city_en": "Montpellier",
        "region": "오크시냐",
        "lat": 43.6108,
        "lng": 3.8767,
        "image_url": "https://images.unsplash.com/photo-1509439581779-560f451d4e93?w=800&q=80",
        "eta_from_start": 200,
        "tags": ["#대학도시", "#광장", "#혁신"],
        "story": (
            "200분째, 프랑스 남부 최대의 "
            "대학 도시 몽펠리에에 도착했습니다. "
            "1220년 설립된 몽펠리에 대학은 "
            "유럽에서 세 번째로 오래된 대학으로, "
            "중세 의학과 법학의 중심지였습니다. "
            "18세기 프랑스 계몽주의의 "
            "사상가들이 이곳에서 "
            "강의를 펼쳤고, "
            "오늘날에도 7만 명의 학생이 "
            "도시에 활력을 불어넣습니다. "
            "코medie 광장은 "
            "프랑스 남부 광장의 "
            "전형을 보여 주며, "
            "주변 카페와 아케이드 아래 "
            "사람들의 대화 소리가 "
            "끊이지 않습니다. "
            "몽펠리에는 전통과 혁신이 "
            "공존합니다. "
            "안티골 지구의 현대 건축과 "
            "구시가지의 중세 골목이 "
            "한 도시 안에서 "
            "대비를 이루죠. "
            "트램웨이가 도시를 가로지르며 "
            "젊은 에너지를 실어 나르고, "
            "창밖으로는 지중해 바람이 "
            "상쾌하게 불어옵니다. "
            "몽펠리에는 과거를 존중하면서도 "
            "미래를 향해 달려가는 "
            "프랑스 남부의 젊은 심장입니다. "
            "Fabre 미술관과 Montpellier "
            "Contemporary는 고전 미술과 "
            "현대 예술을 아우르며, "
            "방문객들에게 풍부한 "
            "문화적 경험을 제공합니다. "
            "매년 여름 Antigone "
            "광장에서는 야외 "
            "음악회와 영화 상영이 "
            "시민과 방문객을 "
            "초대합니다."
        ),
    },
    {
        "id": "arles",
        "city_ko": "아를",
        "city_en": "Arles",
        "region": "프로방스",
        "lat": 43.6766,
        "lng": 4.6278,
        "image_url": "https://images.unsplash.com/photo-1523531294919-4bcd7c65e216?w=800&q=80",
        "eta_from_start": 240,
        "tags": ["#반고흐", "#로마원형경기장", "#카뮈"],
        "story": (
            "240분, 프로방스의 예술 영혼이 "
            "깃든 도시 아를에 도착했습니다. "
            "로마 시대의 원형 경기장과 "
            "고대 극장은 2천 년 전 "
            "로마 제국의 위용을 "
            "오늘날까지 증언합니다. "
            "1888년, 빈센트 반 고흐는 "
            "이곳에서 15개월간 "
            "200점 이상의 작품을 "
            "남겼습니다. "
            "해바라기, 별이 빛나는 밤, "
            "노란 집— 아를의 "
            "강렬한 프로방스 햇빛이 "
            "그의 팔레트를 "
            "변화시켰죠. "
            "20세기에는 알베르 카뮈가 "
            "이 도시와 깊은 인연을 맺었고, "
            "아를 축제는 매년 여름 "
            "세계적인 사진·연극 "
            "축제의 무대가 됩니다. "
            "론 강 델타의 카마르그 "
            "습지는 플라밍고와 "
            "야생 조류의 천국이며, "
            "UNESCO 세계문화유산으로 "
            "지정되어 있습니다. "
            "아를은 예술과 역사, "
            "자연이 하나로 "
            "어우러진 프로방스의 "
            "영혼 그 자체입니다. "
            "매년 4월부터 10월까지 "
            "아를 국제 사진 축제가 "
            "열리며, 전 세계 "
            "사진작가들의 작품이 "
            "로마 유적과 함께 "
            "도시 곳곳을 "
            "장식합니다. "
            "아를의 시장인 "
            "Place du Forum에서는 "
            "신선한 프로방스 "
            "농산물과 꽃다발이 "
            "아침마다 "
            "색채를 더합니다. "
            "반 고흐의 발자취를 "
            "따라 걷는 "
            "산책로도 "
            "인기입니다."
        ),
    },
    {
        "id": "marseille",
        "city_ko": "마르세유",
        "city_en": "Marseille",
        "region": "프로방스-알프-코트다쥐",
        "lat": 43.2965,
        "lng": 5.3698,
        "image_url": "https://images.unsplash.com/photo-1585208798172-77564a53d9df?w=800&q=80",
        "eta_from_start": 300,
        "tags": ["#구항구", "#바스티유", "#북아프리카문화"],
        "story": (
            "300분, 드디어 여정의 종착역 "
            "마르세유에 도착했습니다. "
            "BC 600년, 그리스인들이 "
            "마싸ilia라 이름 붙인 "
            "프랑스에서 가장 오래된 "
            "도시이자, 지중해 최대의 "
            "항구 중 하나입니다. "
            "구 항구(Vieux-Port)를 "
            "둘러싼 파스텔톤 건물들과 "
            "어부들이 바카라스를 "
            "수리하는 풍경은 "
            "수백 년간 변치 않았습니다. "
            "노트르담 드 라 가르드 "
            "대성당은 도시 전체를 "
            "내려다보며 선원들의 "
            "안전을 기원해 왔고, "
            "2013년 유럽 문화수도 "
            "지정 이후 현대 미술관 "
            "MUCEM과 바스티유 요새가 "
            "연결된 새로운 랜드마크가 "
            "탄생했습니다. "
            "마르세유는 북아프리카, "
            "이탈리아, 코르시카의 "
            "문화가 융합된 "
            "다문화의 도시입니다. "
            "부야베스 스튜와 "
            "프로방스의 향신료가 "
            "어우러진 마르세유 요리는 "
            "세계 미식가들의 "
            "사랑을 받고 있죠. "
            "바르셀로나에서 시작된 "
            "300분의 여정, "
            "창밖의 풍경과 함께한 "
            "역사의 이야기— "
            "윈도우 도슨트와 함께해 "
            "주셔서 감사합니다. "
            "마르세유의 Calanques "
            "절벽과 에메랄드빛 "
            "바다는 다음 "
            "모험을 기다리고 "
            "있습니다. "
            "지중해의 바람과 "
            "함께 안전한 "
            "여행 되세요."
        ),
    },
]


# ── Helpers ───────────────────────────────────────────────────────────────────
def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def total_route_km() -> float:
    total = 0.0
    for i in range(1, len(WAYPOINTS)):
        a, b = WAYPOINTS[i - 1], WAYPOINTS[i]
        total += haversine_km(a["lat"], a["lng"], b["lat"], b["lng"])
    return total


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def get_bus_position(elapsed: float) -> tuple[float, float]:
    elapsed = min(max(elapsed, 0), TOTAL_JOURNEY_MIN)
    for i in range(len(WAYPOINTS) - 1):
        start = WAYPOINTS[i]
        end = WAYPOINTS[i + 1]
        if elapsed <= end["eta_from_start"]:
            seg_start = start["eta_from_start"]
            seg_end = end["eta_from_start"]
            duration = seg_end - seg_start
            t = 0.0 if duration == 0 else (elapsed - seg_start) / duration
            lat = lerp(start["lat"], end["lat"], t)
            lng = lerp(start["lng"], end["lng"], t)
            return lat, lng
    last = WAYPOINTS[-1]
    return last["lat"], last["lng"]


def get_current_waypoint_index(elapsed: float) -> int:
    idx = 0
    for i, wp in enumerate(WAYPOINTS):
        if elapsed >= wp["eta_from_start"]:
            idx = i
    return idx


def distance_traveled_km(elapsed: float) -> float:
    elapsed = min(max(elapsed, 0), TOTAL_JOURNEY_MIN)
    total = 0.0
    for i in range(1, len(WAYPOINTS)):
        prev, curr = WAYPOINTS[i - 1], WAYPOINTS[i]
        seg_duration = curr["eta_from_start"] - prev["eta_from_start"]
        if elapsed >= curr["eta_from_start"]:
            total += haversine_km(prev["lat"], prev["lng"], curr["lat"], curr["lng"])
        elif elapsed > prev["eta_from_start"]:
            t = (elapsed - prev["eta_from_start"]) / seg_duration
            lat = lerp(prev["lat"], curr["lat"], t)
            lng = lerp(prev["lng"], curr["lng"], t)
            total += haversine_km(prev["lat"], prev["lng"], lat, lng)
            break
        else:
            break
    return total


def inject_css() -> None:
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@600;700&family=Noto+Sans+KR:wght@400;500;600&display=swap');

        .stApp {{
            background-color: {BG};
            color: {TEXT};
            font-family: 'Noto Sans KR', sans-serif;
        }}

        h1, h2, h3, .serif-heading {{
            font-family: 'Noto Serif KR', serif !important;
            color: {ACCENT} !important;
            font-weight: 700 !important;
        }}

        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 1rem;
            max-width: 1400px;
        }}

        .app-header {{
            border: 1px solid {SECONDARY};
            background: white;
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
        }}

        .app-header h1 {{
            margin: 0;
            font-size: 1.75rem;
            line-height: 1.3;
        }}

        .app-header p {{
            margin: 0.35rem 0 0 0;
            color: {MUTED};
            font-size: 0.95rem;
        }}

        .stat-card {{
            border: 1px solid {SECONDARY};
            background: white;
            border-radius: 10px;
            padding: 0.75rem 0.5rem;
            text-align: center;
        }}

        .stat-label {{
            font-size: 0.72rem;
            color: {MUTED};
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 0.25rem;
        }}

        .stat-value {{
            font-size: 1.15rem;
            font-weight: 600;
            color: {ACCENT};
        }}

        .story-panel {{
            border: 1px solid {SECONDARY};
            background: white;
            border-radius: 12px;
            padding: 1.25rem;
            margin-top: 0.75rem;
        }}

        .story-text {{
            font-size: 0.92rem;
            line-height: 1.75;
            color: {TEXT};
        }}

        .tag-chip {{
            display: inline-block;
            border: 1px solid {SECONDARY};
            background: {SECONDARY};
            color: {ACCENT};
            border-radius: 999px;
            padding: 0.2rem 0.65rem;
            font-size: 0.78rem;
            margin: 0.15rem 0.25rem 0.15rem 0;
        }}

        .audio-live {{
            display: flex;
            align-items: center;
            gap: 0.5rem;
            border: 1px solid {SECONDARY};
            background: #F0F7F1;
            border-radius: 8px;
            padding: 0.5rem 0.75rem;
            margin: 0.5rem 0;
            font-size: 0.85rem;
            color: {ACCENT};
        }}

        .blink-dot {{
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: #2E7D32;
            animation: blink 1.2s ease-in-out infinite;
        }}

        @keyframes blink {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.25; }}
        }}

        .controller-bar {{
            border: 1px solid {SECONDARY};
            background: white;
            border-radius: 12px;
            padding: 1rem 1.25rem;
            margin-top: 1rem;
        }}

        .city-title {{
            font-family: 'Noto Serif KR', serif;
            font-size: 1.4rem;
            color: {PRIMARY};
            margin: 0.5rem 0 0.15rem 0;
        }}

        .city-subtitle {{
            color: {MUTED};
            font-size: 0.88rem;
            margin-bottom: 0.5rem;
        }}

        div[data-testid="stProgressBar"] > div > div {{
            background-color: {PRIMARY};
        }}

        .stButton > button {{
            border: 1px solid {SECONDARY};
            background: white;
            color: {ACCENT};
            border-radius: 8px;
            font-weight: 500;
        }}

        .stButton > button:hover {{
            border-color: {PRIMARY};
            color: {PRIMARY};
            background: {SECONDARY};
        }}

        div[data-testid="stImage"] {{
            border: 1px solid {SECONDARY};
            border-radius: 10px;
            overflow: hidden;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        """
        <div class="app-header">
            <h1>🪟 윈도우 도슨트 <span style="color:#C85A32;font-size:1rem;">Window Docent</span></h1>
            <p>바르셀로나 → 마르세유 · 300분 라이브 버스 여정 시뮬레이션</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_card(label: str, value: str) -> None:
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">{label}</div>
            <div class="stat-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_tts(text: str, trigger_key: str) -> None:
    safe_text = json.dumps(text, ensure_ascii=False)
    safe_key = html.escape(trigger_key)
    components.html(
        f"""
        <script>
        (function() {{
            const key = "{safe_key}";
            const spoken = window.__wd_spoken || {{}};
            if (spoken[key]) return;
            spoken[key] = true;
            window.__wd_spoken = spoken;

            const speak = () => {{
                if (!window.speechSynthesis) return;
                window.speechSynthesis.cancel();
                const u = new SpeechSynthesisUtterance({safe_text});
                u.lang = "ko-KR";
                u.rate = 0.95;
                u.pitch = 1.0;
                const pick = () => {{
                    const voices = window.speechSynthesis.getVoices();
                    const ko = voices.find(v => v.lang && v.lang.startsWith("ko"));
                    if (ko) u.voice = ko;
                    window.speechSynthesis.speak(u);
                }};
                if (window.speechSynthesis.getVoices().length) pick();
                else window.speechSynthesis.onvoiceschanged = pick;
            }};
            setTimeout(speak, 300);
        }})();
        </script>
        """,
        height=0,
    )


def build_map(
    bus_lat: float,
    bus_lng: float,
    elapsed: float,
    selected_idx: int | None,
) -> folium.Map:
    center_lat = sum(w["lat"] for w in WAYPOINTS) / len(WAYPOINTS)
    center_lng = sum(w["lng"] for w in WAYPOINTS) / len(WAYPOINTS)
    m = folium.Map(location=[center_lat, center_lng], zoom_start=7, tiles="CartoDB positron")

    full_coords = [[w["lat"], w["lng"]] for w in WAYPOINTS]
    folium.PolyLine(
        full_coords,
        color=PRIMARY,
        weight=3,
        opacity=0.55,
        dash_array="10, 10",
    ).add_to(m)

    traveled_coords: list[list[float]] = []
    for i in range(len(WAYPOINTS)):
        wp = WAYPOINTS[i]
        if elapsed >= wp["eta_from_start"]:
            traveled_coords.append([wp["lat"], wp["lng"]])
        else:
            break
    if len(traveled_coords) >= 1:
        traveled_coords.append([bus_lat, bus_lng])
        folium.PolyLine(traveled_coords, color=PRIMARY, weight=4, opacity=0.95).add_to(m)
    elif elapsed > 0:
        folium.PolyLine([[WAYPOINTS[0]["lat"], WAYPOINTS[0]["lng"]], [bus_lat, bus_lng]], color=PRIMARY, weight=4, opacity=0.95).add_to(m)

    for i, wp in enumerate(WAYPOINTS):
        is_current = i == get_current_waypoint_index(elapsed)
        is_selected = selected_idx is not None and i == selected_idx
        radius = 9 if is_current or is_selected else 6
        folium.CircleMarker(
            location=[wp["lat"], wp["lng"]],
            radius=radius,
            color=ACCENT if is_current else PRIMARY,
            fill=True,
            fill_color=ACCENT if is_current else SECONDARY,
            fill_opacity=0.9,
            popup=f"<b>{wp['city_ko']}</b><br>{wp['city_en']}",
        ).add_to(m)

    bus_icon = folium.DivIcon(
        html=f"""
        <div style="
            background:{PRIMARY};
            border:2px solid white;
            border-radius:50%;
            width:28px;height:28px;
            display:flex;align-items:center;justify-content:center;
            font-size:14px;color:white;
        ">🚌</div>
        """,
        icon_size=(28, 28),
        icon_anchor=(14, 14),
    )
    folium.Marker([bus_lat, bus_lng], icon=bus_icon, tooltip="현재 버스 위치").add_to(m)

    gps_html = f"""
    <div style="
        position:fixed;bottom:24px;left:24px;z-index:9999;
        background:white;border:1px solid {SECONDARY};
        border-radius:8px;padding:6px 12px;
        font-family:monospace;font-size:12px;color:{ACCENT};
    ">
        GPS {bus_lat:.4f}, {bus_lng:.4f}
    </div>
    """
    m.get_root().html.add_child(folium.Element(gps_html))
    return m


def init_session_state() -> None:
    defaults = {
        "elapsed_time": 0.0,
        "is_playing": False,
        "visited_ids": set(),
        "selected_idx": None,
        "route_km": total_route_km(),
        "tts_text": None,
        "tts_key": "",
        "tts_nonce": 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def queue_tts(text: str, key: str) -> None:
    st.session_state.tts_text = text
    st.session_state.tts_key = key


def tick_journey() -> None:
    if not st.session_state.is_playing:
        return
    if st.session_state.elapsed_time >= TOTAL_JOURNEY_MIN:
        st.session_state.is_playing = False
        return
    st.session_state.elapsed_time = min(
        st.session_state.elapsed_time + SIM_MINUTES_PER_TICK,
        TOTAL_JOURNEY_MIN,
    )
    idx = get_current_waypoint_index(st.session_state.elapsed_time)
    wp = WAYPOINTS[idx]
    if wp["id"] not in st.session_state.visited_ids:
        st.session_state.visited_ids.add(wp["id"])
        queue_tts(wp["story"], f"auto-{wp['id']}")


@st.fragment(run_every=timedelta(seconds=1))
def journey_timer() -> None:
    if st.session_state.is_playing:
        tick_journey()
        st.rerun(scope="app")


def main() -> None:
    st.set_page_config(
        page_title="윈도우 도슨트 | Window Docent",
        page_icon="🪟",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    init_session_state()
    inject_css()
    render_header()
    journey_timer()

    elapsed = st.session_state.elapsed_time
    bus_lat, bus_lng = get_bus_position(elapsed)
    current_idx = get_current_waypoint_index(elapsed)
    display_idx = st.session_state.selected_idx if st.session_state.selected_idx is not None else current_idx
    display_wp = WAYPOINTS[display_idx]

    progress_pct = min(100.0, (elapsed / TOTAL_JOURNEY_MIN) * 100)
    traveled = distance_traveled_km(elapsed)
    remaining_km = max(0.0, st.session_state.route_km - traveled)
    remaining_min = max(0, TOTAL_JOURNEY_MIN - int(elapsed))
    avg_speed = (traveled / (elapsed / 60)) if elapsed > 0 else 0.0

    if st.session_state.tts_text and st.session_state.tts_key:
        render_tts(st.session_state.tts_text, st.session_state.tts_key)
        st.session_state.tts_text = None
        st.session_state.tts_key = ""

    col_map, col_panel = st.columns([7, 5])

    with col_map:
        fmap = build_map(bus_lat, bus_lng, elapsed, st.session_state.selected_idx)
        map_data = st_folium(fmap, width=None, height=520, returned_objects=["last_object_clicked"])
        if map_data and map_data.get("last_object_clicked"):
            click = map_data["last_object_clicked"]
            if click:
                clat, clng = click.get("lat"), click.get("lng")
                if clat is not None and clng is not None:
                    best_i, best_d = 0, float("inf")
                    for i, wp in enumerate(WAYPOINTS):
                        d = haversine_km(clat, clng, wp["lat"], wp["lng"])
                        if d < best_d:
                            best_d, best_i = d, i
                    if best_d < 30:
                        st.session_state.selected_idx = best_i

    with col_panel:
        st.markdown("#### 여정 진행")
        st.progress(progress_pct / 100)

        s1, s2, s3, s4 = st.columns(4)
        with s1:
            render_stat_card("진행률", f"{progress_pct:.0f}%")
        with s2:
            render_stat_card("남은 거리", f"{remaining_km:.0f} km")
        with s3:
            render_stat_card("평균 속도", f"{avg_speed:.0f} km/h")
        with s4:
            render_stat_card("남은 시간", f"{remaining_min} 분")

        st.image(display_wp["image_url"], use_container_width=True)
        st.markdown(
            f'<p class="city-title">{display_wp["city_ko"]}</p>'
            f'<p class="city-subtitle">{display_wp["city_en"]} · {display_wp["region"]}</p>',
            unsafe_allow_html=True,
        )

        is_live = st.session_state.is_playing or (
            display_idx == current_idx and elapsed < TOTAL_JOURNEY_MIN
        )
        if is_live and display_idx == current_idx:
            st.markdown(
                '<div class="audio-live"><span class="blink-dot"></span> 라디오 DJ 스토리 재생 중…</div>',
                unsafe_allow_html=True,
            )

        st.markdown('<div class="story-panel">', unsafe_allow_html=True)
        full_story = display_wp["story"] + STORY_CODA
        st.markdown(f'<p class="story-text">{full_story}</p>', unsafe_allow_html=True)
        tags_html = "".join(f'<span class="tag-chip">{t}</span>' for t in display_wp["tags"])
        st.markdown(tags_html, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        if st.button("🔊 스토리 다시 듣기", key="replay_tts"):
            st.session_state.tts_nonce += 1
            queue_tts(
                display_wp["story"],
                f"manual-{display_wp['id']}-{st.session_state.tts_nonce}",
            )
            st.rerun()

    st.markdown('<div class="controller-bar">', unsafe_allow_html=True)
    st.markdown("##### 🎛️ 여정 컨트롤러")
    c1, c2, c3, c4, c5 = st.columns([2, 2, 2, 2, 3])

    with c1:
        if st.button("▶ 재생", use_container_width=True):
            if elapsed >= TOTAL_JOURNEY_MIN:
                st.session_state.elapsed_time = 0.0
                st.session_state.visited_ids = set()
            st.session_state.is_playing = True
            idx = get_current_waypoint_index(st.session_state.elapsed_time)
            wp = WAYPOINTS[idx]
            if wp["id"] not in st.session_state.visited_ids:
                st.session_state.visited_ids.add(wp["id"])
                queue_tts(wp["story"], f"auto-{wp['id']}")
            st.rerun()

    with c2:
        if st.button("⏸ 일시정지", use_container_width=True):
            st.session_state.is_playing = False
            st.rerun()

    with c3:
        if st.button("⏭ 다음 마을", use_container_width=True):
            next_idx = min(current_idx + 1, len(WAYPOINTS) - 1)
            st.session_state.elapsed_time = float(WAYPOINTS[next_idx]["eta_from_start"])
            wp = WAYPOINTS[next_idx]
            if wp["id"] not in st.session_state.visited_ids:
                st.session_state.visited_ids.add(wp["id"])
                queue_tts(wp["story"], f"auto-{wp['id']}")
            st.session_state.selected_idx = next_idx
            st.rerun()

    with c4:
        if st.button("↺ 리셋", use_container_width=True):
            st.session_state.elapsed_time = 0.0
            st.session_state.is_playing = False
            st.session_state.visited_ids = set()
            st.session_state.selected_idx = None
            st.rerun()

    with c5:
        waypoint_names = [f"{w['city_ko']} ({w['eta_from_start']}분)" for w in WAYPOINTS]
        chosen = st.selectbox(
            "마을 선택",
            options=list(range(len(WAYPOINTS))),
            format_func=lambda i: waypoint_names[i],
            index=display_idx,
            label_visibility="collapsed",
        )
        if chosen != st.session_state.selected_idx:
            st.session_state.selected_idx = chosen

    st.markdown("</div>", unsafe_allow_html=True)

    with st.expander("📊 여정 데이터 (개발자용)"):
        df = pd.DataFrame(
            [
                {
                    "도시": w["city_ko"],
                    "ETA(분)": w["eta_from_start"],
                    "위도": w["lat"],
                    "경도": w["lng"],
                    "방문": "✓" if w["id"] in st.session_state.visited_ids else "",
                }
                for w in WAYPOINTS
            ]
        )
        st.dataframe(df, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
