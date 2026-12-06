#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HOZOO MD — TIKTOK LIVE REPORTER (WEB UI + CLOUDFLARED)
Multi-account cookie pool. Round-robin rotation per request.
Single-file. Flask UI + threaded reporter + auto public tunnel.
"""

import re, os, sys, json, time, random, string, shutil, threading, subprocess, requests
from urllib.parse import urlparse
from flask import Flask, request, jsonify, Response

# ─────────────────────────────────────────────────────────────
# CONFIG — COOKIE POOL (4 AKUN)
# ─────────────────────────────────────────────────────────────
COOKIE_POOL = [
    # AKUN 1
    (
        "delay_guest_mode_vid=5;last_visited_page=%7B%22lastPage%22%3A%22personal_homepage%22%2C%22lastPageAt%22%3A1794879639680%7D;"
        "tt-target-idc-sign=TcBVHMnARmnwwLxYi0Os9dJ3Ac_J4kB8Cq3z8IOY_ryZ36lv5NdpEZqEidgKVzgaQ4byVGouUG7xwfENeTZqLnFHdguFj3OpUGt-SrdX3x-TX2v7r4Iox6j0vNPXccRXbOHk3xrEiuUTZGNxi2CmpYsbw68sxgViAL-DYF3coMj7OEz0ijb27LGPVZit6-_eUXBQLbvOukLOOYt5g7-yaxFt_PbdheatZZDkwIR94Z0_bkdDBxYxPGqt3Qt7FSBlPavGvZbAZ88cwcL8j-_zRGomwIjMXOOgLn1DfjJzs46BBZYSwcfnntQx8Q1_5PhBxG2iGlwaBwP6V5W4UsPUB1sHeVt_Xm4XWQgog6iG3y6F3lO_dwOpmz0DssWy5tX0HNrjIt1SVL6NCZmIEtacntJh8DxoGTCVZ7JViXQDmEvadiF-l8LduUanYHIJh797uD6sbaXfGRBqrGhfNsnvy3YYY6L5XwEXOTZs6tq4HqqUyj4KqKmHeDIzQrmQyGCT;"
        "living_user_id=569851873889;"
        "msToken=Mf6Hrl9gkgF6kTPHMfwlvgLJrejQ-6fwK9Q-dpVnryYMktzWuefSIfKqCc4D6a2_vqs04_59TKZTBMDOZWmdqRbxeyP8Uq85e0vZu2HY40Pc_I0A0KvE6UuUGDjGkqwoInOyIkoFzmiWVLVzgZze8rMgJkyHAMHUbAPrBOcKog==;"
        "tt_session_tlb_tag=sttt%7C4%7CQDZzTI5C-GmoEm_WkiaDuv_________3XsI_YfkKU7HloU7C82J-tAespbq9BL-w8ZYnPlpkVOQ%3D;"
        "sid_guard=4036734c8e42f869a8126fd6922683ba%7C1794755689%7C15552000%7CFri%2C+14-May-2027+15%3A14%3A49+GMT;"
        "ttwid=1%7CrJrGEL9OQKKb5ob_qtid6Z7AY8fdLBlZxjSVAMwnHAE%7C1794882816%7C2818b9166ef63878497500857bcf2cabf56915803f7e604f9b19f275f4fe9f02;"
        "uid_tt=9c7670022168aa5dce002fe64bf714fec6c998bc646af3807cc43427fb46ec0e;"
        "store-idc=alisg;"
        "ssid_ucp_v1=1.0.1-KDI5YTllZjliN2VmN2ZlZDJhMWMxNzQ5ZWYwNDMwZGQ0MjVmZjg3OGMKIgiBiI7u1Lv1oWoQ6Zjn1wYYswsgDDDyq4_SBjgBQOoHSAQQAxoDc2cxIiA0MDM2NzM0YzhlNDJmODY5YTgxMjZmZDY5MjI2ODNiYTJOCiAwNIcrLWFkue590rp6FaDcy-D6DkEkMiBABqBNP1VNXhIgjIz89Ra8Sk7U3d_gMShi0BzFhdujhMt8XWNiFcJScIcYAyIGdGlrdG9r;"
        "tiktok_webapp_theme=light;"
        "cmpl_token=AgQYAPOg_hfkTtK6fTt6xfFdOPCSnp2d2P-DK2Cr9uY;"
        "d_ticket=c39722e883bbc5c9e65b1dd904870b8ea983c;"
        "multi_sids=7704926800665543700%3A01392e60d497e3a82bf94126c65e2417%7C7657198937929122817%3A4036734c8e42f869a8126fd6922683ba;"
        "odin_tt=ee0cb83e0d79e352e46d6937fcfe91c007b7809eeca368a508d3184a42a1562c7fd259eac4721a18c9dd6367b9b186f37bd888abaf7d3325c4605efaf9cd195a7aae5c5e6b99ca74dd720c1ea8365790;"
        "sessionid=4036734c8e42f869a8126fd6922683ba;"
        "sessionid_ss=4036734c8e42f869a8126fd6922683ba;"
        "sid_tt=4036734c8e42f869a8126fd6922683ba;"
        "sid_ucp_v1=1.0.1-KDI5YTllZjliN2VmN2ZlZDJhMWMxNzQ5ZWYwNDMwZGQ0MjVmZjg3OGMKIgiBiI7u1Lv1oWoQ6Zjn1wYYswsgDDDyq4_SBjgBQOoHSAQQAxoDc2cxIiA0MDM2NzM0YzhlNDJmODY5YTgxMjZmZDY5MjI2ODNiYTJOCiAwNIcrLWFkue590rp6FaDcy-D6DkEkMiBABqBNP1VNXhIgjIz89Ra8Sk7U3d_gMShi0BzFhdujhMt8XWNiFcJScIcYAyIGdGlrdG9r;"
        "store-country-code=id;"
        "tiktok_webapp_theme_source=light;"
        "tt-target-idc=alisg;"
        "tt_chain_token=Vnj9e5s1LAr2G4opRznO0A==;"
        "tt_csrf_token=g36Vlx36-I6Gn7E-4Zq0b2s-kkVIaFB3XrVA;"
        "uid_tt_ss=9c7670022168aa5dce002fe64bf714fec6c998bc646af3807cc43427fb46ec0e"
    ),
    # AKUN 2
    (
        "delay_guest_mode_vid=5;last_visited_page=%7B%22lastPage%22%3A%22personal_homepage%22%2C%22lastPageAt%22%3A1795971442386%7D;"
        "tt-target-idc-sign=nOodT_5VBMDoe1Nb1lPh7awLI85hN8XHNWjmF2u5b0TcFOjwIaWl9E07RGTsS6Wphob3rVusjJY7_lGUhltSY_HsD5Mi-AmQh0w9-brRVgVAdDFtaH7QP77fhejgmXg2NhmUp0ErjTQyi3sh929AQRjJav_XrA4FB5x6drWneEEEO5-qrXNZHa2ezR2M9Hb5VXgaO9IU038qd7Drc-JsElL4lvFbD3R-_Ve7hBtYfbS6x602mMnkx1PhF2Wdm3IN2dDMSNWNRF2CsQQNGcmHug4XAervpE0C-QwsmZXziR81HgyZDdjHXvdDf_MBc2rzLf95vlggk60xAFKvOyKjEbaBNctoQU1-VRsVjrV7er0_zXDQZEKo1jzWuxb684Acm4M1FDnaFVvy8xq6AexfEkLpQViN0f0nxx2fJLhxFZ6aribpBP3Q39oqzR6g-t5maLFdV3L0VZeFuUHTgm4o2o0L7DhakX5Xb5Ys_koF5BRaBh8ObJ5QJfapyGdZpJ1z;"
        "living_user_id=569851873889;"
        "msToken=W7ta0fAzxxvIrbiFDkvYqnJJlINFRCPEpsBNIRPbzfwESRMyOozMdUuBuyeWsn-L_DDW9NDLGjPZioV7FzsZ0_HCMMGlGnZUrla3z0cI_nUo6skdzLEqknLN9CifbV_bzY3pU_RHmCM_GVupbOmMagRRCpYKykI_tWuoqzIpMkU=;"
        "tt_session_tlb_tag=sttt%7C4%7CAppqmcS1eP8XrVAHE5VMeP_________XIYDTSR9vD6rMKBiKogJLZUxGpPVdqFXsJ8ETpRRBg_E%3D;"
        "sid_guard=029a6a99c4b578ff17ad500713954c78%7C1795967139%7C15552000%7CFri%2C+28-May-2027+15%3A45%3A39+GMT;"
        "ttwid=1%7CrJrGEL9OQKKb5ob_qtid6Z7AY8fdLBlZxjSVAMwnHAE%7C1795971456%7C1242118665c94e302cdafddcc16afc73093779805763a54aa43def7b8c4b8a5f;"
        "tt_ticket_guard_has_set_public_key=1;"
        "tiktok_webapp_lang=id-ID;"
        "store-country-code-src=uid;"
        "uid_tt=19b95551319660554b496288ec012aaf58d092fd54c927757fa76f0ffc3600c7;"
        "store-country-sign=MEIEDP3TYA6QlcPOodnCRQQgfqk90fb0q0J1RgqivPTQ9B1MnBi8u4Cyu1wfy25e4IIEEIuNPmcjFKz4Zco4BqenHYU;"
        "tiktok_pc_web_lang=id-ID;"
        "store-idc=alisg;"
        "ssid_ucp_v1=1.0.1-KDA0ODk3MTg2NDJiMjI3MzIxOGU5MGRkMzNjOGY2ZDY2M2IzNWI1OWMKIgiBiI7u1Lv1oWoQo5Gx2AYYswsgDDDyq4_SBjgBQOoHSAQQAxoDc2cxIiAwMjlhNmE5OWM0YjU3OGZmMTdhZDUwMDcxMzk1NGM3ODJOCiAwnwc_AWi8x9v2GeYfHZ9OshSUxo98qnvRCNevuexmDhIge1K8A5gooMvVzIDDaikNqbgz6-Eb448GuuNn0XPPu5kYASIGdGlrdG9r;"
        "tiktok_webapp_theme=dark;"
        "cmpl_token=AgQYAPOg_hfkTtK6fTt6xfFdOPCSnp2d2P-DK2CrJAU;"
        "d_ticket=668cd5056a8947bbca02075bfe857b78a983c;"
        "last_login_method=email;"
        "multi_sids=7704926800665543700%3A01392e60d497e3a82bf94126c65e2417%7C7657198937929122817%3A029a6a99c4b578ff17ad500713954c78;"
        "odin_tt=edaa9c11893e87c111220e19be0792d78c5ea50d8ebfdd36bf6cca2f8df5f19d2a97776cd91cdf471c2c4c5e2905f0a9a715f5552658e4df40a83780d5dd62529d441119b77bee498231f96c1dfcbff0;"
        "passport_fe_beating_status=true;"
        "sessionid=029a6a99c4b578ff17ad500713954c78;"
        "sessionid_ss=029a6a99c4b578ff17ad500713954c78;"
        "sid_tt=029a6a99c4b578ff17ad500713954c78;"
        "sid_ucp_v1=1.0.1-KDA0ODk3MTg2NDJiMjI3MzIxOGU5MGRkMzNjOGY2ZDY2M2IzNWI1OWMKIgiBiI7u1Lv1oWoQo5Gx2AYYswsgDDDyq4_SBjgBQOoHSAQQAxoDc2cxIiAwMjlhNmE5OWM0YjU3OGZmMTdhZDUwMDcxMzk1NGM3ODJOCiAwnwc_AWi8x9v2GeYfHZ9OshSUxo98qnvRCNevuexmDhIge1K8A5gooMvVzIDDaikNqbgz6-Eb448GuuNn0XPPu5kYASIGdGlrdG9r;"
        "store-country-code=id;"
        "tiktok_webapp_theme_source=auto;"
        "tt-target-idc=alisg;"
        "tt_chain_token=Vnj9e5s1LAr2G4opRznO0A==;"
        "tt_csrf_token=VQvkSDHu-jzGiIgY_lO-HCSP7D2ZYfxZJEd8;"
        "uid_tt_ss=19b95551319660554b496288ec012aaf58d092fd54c927757fa76f0ffc3600c7"
    ),
    # AKUN 3
    (
        "delay_guest_mode_vid=5;last_visited_page=%7B%22lastPage%22%3A%22personal_homepage%22%2C%22lastPageAt%22%3A1795599919316%7D;"
        "tt-target-idc-sign=AQnFTY1AS81kE9cIWaNZKEXbQBrRC48nGU-pVSuEVOo0X1ZihEnd8Gz0hOMX_QiSn1CmtIm5azPpI3velwf71SabNH7vyTZmLu4XG3bSPy_v83-RDngTfwvHjuyHOWpndtLKwXyNHIYN34_RzSlp2Y-yvm69EyJZ8x4hdF1pDcHdjhRprHW8KifalfrdJGG6IUwN5LLq4dYynp9zUHXG9uBtDMFVMVa-bIjG499arrooGLVtBGkY05NO-ZQ4Lk8jUZmOVmlH3r1T0y3-XQbo1G_e_qfc1HtdgYizrgvSv4AjgXdnHGFBLIOrm8tBw4r1F9ooUGCTzsdzOBOiHeEc0YibqmpsiqFK2Gjva4eUJuwkDHHS48IU0x03iGOVoSEQTUb_Ni7Y4fOag4WHF9V9hLBCz7fg0szPBXPAjFXQEamxQwSu-cTFSYJJoChlIDRVr52rQpZKmgUZG92UtiM0oGjKYTH8lpmFKE-5aV324T7nNZSp8ku_HnDDqUFjSBT-;"
        "living_user_id=153295816111;"
        "msToken=t3WAFkKaIqii9eNHPCVusN0JzVvrJOusV5-2JPabGQm5Nxd4YvS2fE3sdyImW4tzshtqOvn4MzoFcmjIaaYyESthXfFPg6JrkghC_Ykn7r-bOlpEpbmLmQmWGANfhPOigMM0J1_FjIMPtNasceWrI-HpSaEhTa7cH1d01mY=;"
        "tt_session_tlb_tag=sttt%7C1%7CsWH4UZ23bTS4VVufd7G4If________-0LVdfZ0bHZzBA5nhWgbAiRJYxwKgt8oFukiucUfgyC9c%3D;"
        "sid_guard=b161f8519db76d34b8555b9f77b1b821%7C1794979133%7C15551999%7CMon%2C+17-May-2027+05%3A18%3A52+GMT;"
        "ttwid=1%7CdUcmG590LF6TXcbm-NvRF4vcDq9rcH9zjTd3v6ClXj4%7C1795599812%7Cc49df089420a98a4bea736989ba268c8b1949e7f06075bdc7402b75fb337de3c;"
        "tt_ticket_guard_has_set_public_key=1;"
        "store-country-code-src=uid;"
        "uid_tt=3c8c44a8e84ad7bc8ca6e70cb9dec7454b87d8f1e5eefb0e7c9ee6d676f5aa87;"
        "store-country-sign=MEIEDK41zN4L-8gktcn5LwQgAu_OQpXpgcpGNHqzJbgoZif8ZcTzVxzHmUb6O6oGIfMEENI2HVbwijJ4K5FfpZ4VbQQ;"
        "store-idc=alisg;"
        "ssid_ucp_v1=1.0.1-KDMxMjFiYmI2NjIxOTZlZmY0NjgwZDY4MDc4YzdjZGIyNTI4YTRmY2YKIgiIiK_Wo6f3p2cQver01wYYswsgDDDHvL-6BjgHQPQHSAQQAxoCbXkiIGIxNjFmODUxOWRiNzZkMzRiODU1NWI5Zjc3YjFiODIxMk4KINi2FQDOSa9w955GbYYGVQ8NkRYVXDhCSi6hUFB2kOLjEiChZUKgkvvGVWc7BmROM63ew1n4Mnn9gGGPVQDenWN-XBgCIgZ0aWt0b2s;"
        "tiktok_webapp_theme=light;"
        "cmpl_token=AgQYAPOg_hfkTtK3cTOdsvkdMfCZi5TpH7-XK2Cr5Go;"
        "d_ticket=b9990e1e948a2f86ed34297a15aae2e7f6409;"
        "guest_mode_flag=1;"
        "last_login_method=QRcode;"
        "multi_sids=7608811827897025558%3Aba62c588626ec66670a45987968dae54%7C7359389203803423749%3A9468eb6373c0c045faf20f5fdf593ead%7C7444411951230993416%3Ab161f8519db76d34b8555b9f77b1b821;"
        "odin_tt=8f1dc633f94448fcbd19a5029bd19748be279d9f0b13ae1c0ce995810618d4041e069d8ddfc25c0d4da3192351fd90660c1ee7406eb5762dffdaedf7d00b4ed9b3017d34cdb938e1f3740470cb2cbce3;"
        "passport_fe_beating_status=true;"
        "sessionid=b161f8519db76d34b8555b9f77b1b821;"
        "sessionid_ss=b161f8519db76d34b8555b9f77b1b821;"
        "sid_tt=b161f8519db76d34b8555b9f77b1b821;"
        "sid_ucp_v1=1.0.1-KDMxMjFiYmI2NjIxOTZlZmY0NjgwZDY4MDc4YzdjZGIyNTI4YTRmY2YKIgiIiK_Wo6f3p2cQver01wYYswsgDDDHvL-6BjgHQPQHSAQQAxoCbXkiIGIxNjFmODUxOWRiNzZkMzRiODU1NWI5Zjc3YjFiODIxMk4KINi2FQDOSa9w955GbYYGVQ8NkRYVXDhCSi6hUFB2kOLjEiChZUKgkvvGVWc7BmROM63ew1n4Mnn9gGGPVQDenWN-XBgCIgZ0aWt0b2s;"
        "store-country-code=id;"
        "tiktok_webapp_theme_source=auto;"
        "tt-target-idc=alisg;"
        "tt_chain_token=7CCrGY1Z+Fy6vTBaFXrKLQ==;"
        "tt_csrf_token=IGAJ8f4a-aqOcax5cA2DtH71prfeietQcRfY;"
        "uid_tt_ss=3c8c44a8e84ad7bc8ca6e70cb9dec7454b87d8f1e5eefb0e7c9ee6d676f5aa87"
    ),
    # AKUN 4
    (
        "delay_guest_mode_vid=5;last_visited_page=%7B%22lastPage%22%3A%22personal_homepage%22%2C%22lastPageAt%22%3A1795600247607%7D;"
        "tt-target-idc-sign=JO3j0-ZNDGYgIQI8HEnpXNsfM3FNUQVW3G1LIr37AUVqZToxNcbhkY8FLeAk1-w7uSaqxIPCteQKG2lkAXAbE2iQq5ijuMFMrh8-KiMfB7NTY4R0jYUYT6I5p6QfrgWnjJ4LT823onp0QJtHegcLglowYTQVTll1B2e8CXzdRhrv2XmVplef2R_zFvKI2TKjWHyHI1816WYUHg4M7lsz9MBJLLM-Jc8XPFHl_4p0w65c--cQpv8GSRi4BERWu8aXyhWoeifVHZ99KTHifh0F2nY7zr4uE0SYkq5DDtzmP3fkz2wW5kRu-LSnpszfdBCNAKmnzBNNt0_d1kbxgJwloXaxnjbl5NTykUQ_4AovH2Xqk2m_sTFPXz_o8gGwev-rcE_OIj4DwuORLJ8kCMyWEqdNEpq8H27wP_qRn4etTozTsodJ676MPcnoZVDSEqDOm-ItFBCJcKvqlb8u8mDWdHXsrNXSeQjvoCqoy2JSn6giYMUJIR2sJqx48Rgb1oTv;"
        "living_user_id=153295816111;"
        "msToken=KtdRv1CA_yGyP5iiT_s7iRI5V7Qv_hn5S075JY58n2S2RV5cejMCHEXL6ufxx35DZCZg0e0Ru1Hsz3ZrFipPrk6FcVgbCxDmOqkidvS8bP3p11zpDunv4OmJqhus2x6lJp8MUT_aocoN79FEdRZ_I_Icy-kWsklF_ow4;"
        "tt_session_tlb_tag=sttt%7C3%7ClEp5ziRUcNyv1zcEYVUygP_________bi3izL-LnL2IqSyyahIB2tr8G63zhZD7YJRiDCYZ8Wxs%3D;"
        "sid_guard=944a79ce245470dcafd7370461553280%7C1795600222%7C15552000%7CMon%2C+24-May-2027+09%3A50%3A22+GMT;"
        "ttwid=1%7CdUcmG590LF6TXcbm-NvRF4vcDq9rcH9zjTd3v6ClXj4%7C1795600158%7C116a4f541dd49b1fe403e9b025e7a040f1485ef8b9515a4f095ebb36ae1e1525;"
        "tt_ticket_guard_has_set_public_key=1;"
        "store-country-code-src=uid;"
        "uid_tt=97e8d849fac99ba68447a1ad20851c2504800b8a61cf5a45ba1c5bc38955e62f;"
        "store-country-sign=MEIEDIyWL7QO-fDInjH6mQQgR76k_kxxAiL0XKYemic4DWhADf3NExRGDEEy0OH-ykwEEJcbyPXuQF7wP2PxU3nTl3E;"
        "s_v_web_id=verify_mwvxwuv7_P2x2XZcc_9zzv_4mdh_9VdU_ArdCr8Ua4iMM;"
        "store-idc=alisg;"
        "ssid_ucp_v1=1.0.1-KGI3ZjUyMzg0NTYxNGE4MzI1NDYyNTQ1ZTY0ZWUzNzUwZGY4NDljYmIKIgiUiJG2rcrx9WoQ3t6a2AYYswsgDDDujK_XBjgHQPQHSAQQAxoDbXkyIiA5NDRhNzljZTI0NTQ3MGRjYWZkNzM3MDQ2MTU1MzI4MDJOCiD4k7K1f4Aug6m190vKIhrNlzzvlSgPqBzVBp57H9z8nxIgJjKOAq0fPUHazZDgs49mwjeuDt9hmZL9NqyIk7FwB-cYASIGdGlrdG9r;"
        "tiktok_webapp_theme=light;"
        "cmpl_token=AgQYAPOg_hfkTtK61Sj1XvadLfCZi5TpH7-XK2CrPfo;"
        "d_ticket=9840a1a5c40758531bf011346b98d7fbf6409;"
        "guest_mode_flag=1;"
        "last_login_method=QRcode;"
        "multi_sids=7608811827897025558%3Aba62c588626ec66670a45987968dae54%7C7359389203803423749%3A9468eb6373c0c045faf20f5fdf593ead%7C7704469646640170004%3A944a79ce245470dcafd7370461553280;"
        "odin_tt=6d0d7f127702880f496af840d07bc94c3e5029c20aaf0a377017ac2e6ee9da578193c5c51ae0426a3335e10b522f1a51c64fb924e2c79bf4c065a63f4e706c9cfa079011208129939f110bdba04fd271;"
        "passport_fe_beating_status=true;"
        "sessionid=944a79ce245470dcafd7370461553280;"
        "sessionid_ss=944a79ce245470dcafd7370461553280;"
        "sid_tt=944a79ce245470dcafd7370461553280;"
        "sid_ucp_v1=1.0.1-KGI3ZjUyMzg0NTYxNGE4MzI1NDYyNTQ1ZTY0ZWUzNzUwZGY4NDljYmIKIgiUiJG2rcrx9WoQ3t6a2AYYswsgDDDujK_XBjgHQPQHSAQQAxoDbXkyIiA5NDRhNzljZTI0NTQ3MGRjYWZkNzM3MDQ2MTU1MzI4MDJOCiD4k7K1f4Aug6m190vKIhrNlzzvlSgPqBzVBp57H9z8nxIgJjKOAq0fPUHazZDgs49mwjeuDt9hmZL9NqyIk7FwB-cYASIGdGlrdG9r;"
        "store-country-code=id;"
        "tiktok_webapp_theme_source=auto;"
        "tt-target-idc=alisg;"
        "tt_chain_token=7CCrGY1Z+Fy6vTBaFXrKLQ==;"
        "tt_csrf_token=IGAJ8f4a-aqOcax5cA2DtH71prfeietQcRfY;"
        "uid_tt_ss=97e8d849fac99ba68447a1ad20851c2504800b8a61cf5a45ba1c5bc38955e62f"
    ),
]

REPORT_REASONS = ["1001","1002","1003","1004","1005","1006","1007","1008","1009","1010","1011","1012"]
MIN_DELAY = 1.0
MAX_DELAY = 1.5
MAX_THREADS = 10           # 4 akun × ~2-3 req/thread = saturasi
MAX_THREADS_PER_ACCOUNT = 3

HEADER_IMG = "https://i.ibb.co/2ffFYvT/file-00000000152c820b91aea460dfc35e5b.png"
MENU_IMG   = "https://i.ibb.co/2ffFYvT/file-00000000152c820b91aea460dfc35e5b.png"

BASE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "Origin": "https://www.tiktok.com",
    "Referer": "https://www.tiktok.com/",
    "X-Requested-With": "XMLHttpRequest",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
}

# ─────────────────────────────────────────────────────────────
# COOKIE POOL — THREAD-SAFE ROTATOR
# ─────────────────────────────────────────────────────────────
def parse_cookie(cookie_str: str) -> dict:
    cookies = {}
    for part in cookie_str.split(";"):
        part = part.strip()
        if "=" in part:
            k, v = part.split("=", 1)
            cookies[k.strip()] = v.strip()
    return cookies

class CookieRotator:
    """Round-robin across every cookie in the pool. Thread-safe."""
    def __init__(self, cookie_strings):
        self._lock = threading.Lock()
        self._idx = 0
        self._pool = []
        for raw in cookie_strings:
            parsed = parse_cookie(raw)
            self._pool.append({
                "raw": raw,
                "cookies": parsed,
                "uid": parsed.get("uid_tt", "") or parsed.get("living_user_id", ""),
                "csrf": parsed.get("tt_csrf_token", "") or "".join(
                    random.choices(string.ascii_letters + string.digits + "_-", k=32)
                ),
                "session": None,   # built lazily
            })
        if not self._pool:
            raise RuntimeError("cookie pool kosong")

    def size(self) -> int:
        return len(self._pool)

    def next(self) -> dict:
        with self._lock:
            entry = self._pool[self._idx % len(self._pool)]
            self._idx += 1
        if entry["session"] is None:
            sess = requests.Session()
            sess.cookies.update(entry["cookies"])
            sess.headers.update(BASE_HEADERS)
            entry["session"] = sess
        return entry

    def all_entries(self):
        return list(self._pool)

# ─────────────────────────────────────────────────────────────
# TARGET SCRAPE
# ─────────────────────────────────────────────────────────────
def extract_username(url: str):
    parsed = urlparse(url)
    match = re.search(r"/@([^/]+)/live", parsed.path)
    if match:
        return match.group(1)
    match = re.search(r"/@([^/]+)", parsed.path)
    if match:
        return match.group(1)
    return None

def generate_device_id() -> str:
    return "".join(random.choices(string.digits, k=19))

def scrape_room_info(username: str, session: requests.Session) -> dict:
    api_url = f"https://www.tiktok.com/api-live/user/room/?aid=1988&uniqueId={username}&sourceType=54"
    try:
        r = session.get(api_url, timeout=15)
        if r.status_code == 200:
            data = r.json()
            user = data.get("data", {}).get("user", {})
            if user.get("roomId"):
                return {
                    "room_id": str(user["roomId"]),
                    "sec_uid": user.get("secUid", ""),
                    "nickname": user.get("nickname", ""),
                    "user_id": user.get("id", ""),
                }
    except Exception:
        pass

    html_url = f"https://www.tiktok.com/@{username}/live"
    try:
        r = session.get(html_url, timeout=20)
        if r.status_code == 200:
            out = {}
            m = re.search(r'"roomId":"(\d+)"', r.text) or re.search(r'roomId=(\d+)', r.text)
            if m:
                out["room_id"] = m.group(1)
            ms = re.search(r'"secUid":"([^"]+)"', r.text)
            if ms:
                out["sec_uid"] = ms.group(1)
            return out
    except Exception:
        pass
    return {}

# ─────────────────────────────────────────────────────────────
# REPORTER ENGINE — MULTI ACCOUNT
# ─────────────────────────────────────────────────────────────
class TikTokLiveReporter:
    def __init__(self, cookie_pool, live_url, threads: int = MAX_THREADS):
        self.rotator = CookieRotator(cookie_pool)
        self.live_url = live_url
        self.username = extract_username(live_url)
        self.room_data = {}
        self.lock = threading.Lock()
        self.ok = 0
        self.fail = 0
        self.total = 0
        self.running = False
        self.threads_requested = threads
        self.log = []

    def _log(self, msg: str):
        line = f"[{time.strftime('%H:%M:%S')}] {msg}"
        with self.lock:
            self.log.append(line)
            if len(self.log) > 250:
                self.log = self.log[-250:]
        print(line)

    def get_target_info(self) -> bool:
        if not self.username:
            self._log("gagal ekstrak username dari URL")
            return False
        self._log(f"scraping target @{self.username} (pool={self.rotator.size()} akun)")
        # pakai akun pertama buat scraping, rotasi kalau gagal
        for attempt in range(self.rotator.size()):
            entry = self.rotator.next()
            info = scrape_room_info(self.username, entry["session"])
            if info.get("room_id"):
                self.room_data = info
                self._log(f"room_id: {info['room_id']} (akun#{attempt+1})")
                if info.get("nickname"):
                    self._log(f"nickname: {info['nickname']}")
                return True
        self._log("gagal dapat room_id — akun live? cookie valid?")
        return False

    def send_report(self, reason_code: str) -> bool:
        if not self.room_data.get("room_id"):
            return False
        entry = self.rotator.next()
        try:
            url = "https://www.tiktok.com/api/report/"
            payload = {
                "object_id": self.room_data["room_id"],
                "report_type": "live",
                "reason": reason_code,
                "report_source": "web",
                "room_id": self.room_data["room_id"],
                "owner_id": entry["uid"],
                "reporter_id": entry["uid"],
                "extra": json.dumps({
                    "live_url": self.live_url,
                    "reporter_id": entry["uid"],
                    "platform": "web",
                    "device_id": generate_device_id(),
                }),
            }
            headers = {
                "X-Secsdk-Csrf-Token": entry["csrf"],
                "Referer": self.live_url,
            }
            r = entry["session"].post(url, data=payload, headers=headers, timeout=15)
            if r.status_code in (200, 201, 204):
                with self.lock:
                    self.ok += 1
                return True
            with self.lock:
                self.fail += 1
            return False
        except Exception:
            with self.lock:
                self.fail += 1
            return False

    def worker(self):
        while self.running:
            try:
                reason = random.choice(REPORT_REASONS)
                self.send_report(reason)
                with self.lock:
                    self.total += 1
                time.sleep(random.uniform(MIN_DELAY, MAX_DELAY))
            except Exception:
                time.sleep(1)

    def start(self, threads: int = None) -> bool:
        if self.running:
            return False
        if not self.get_target_info():
            return False
        n = threads or self.threads_requested
        self.running = True
        self._log(f"akun aktif: {self.rotator.size()}")
        self._log(f"threads: {n}  delay: {MIN_DELAY}–{MAX_DELAY}s")
        self._log("mulai report tanpa henti...")
        for i in range(n):
            threading.Thread(target=self.worker, daemon=True).start()
            time.sleep(0.15)
        return True

    def stop(self):
        self.running = False
        self._log("berhenti.")

    def stats(self) -> dict:
        with self.lock:
            return {
                "running": self.running,
                "total": self.total,
                "ok": self.ok,
                "fail": self.fail,
                "room_id": self.room_data.get("room_id", ""),
                "nickname": self.room_data.get("nickname", ""),
                "username": self.username or "",
                "accounts": self.rotator.size(),
            }

    def tail(self, n: int = 50):
        with self.lock:
            return self.log[-n:]

# ─────────────────────────────────────────────────────────────
# CLOUDFLARED TUNNEL
# ─────────────────────────────────────────────────────────────
PUBLIC_URL = {"url": ""}

def find_cloudflared() -> str:
    path = shutil.which("cloudflared")
    if path:
        return path
    for cand in ("/data/data/com.termux/files/usr/bin/cloudflared",
                 "/usr/local/bin/cloudflared",
                 "/usr/bin/cloudflared",
                 os.path.expanduser("~/cloudflared")):
        if os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    return ""

def start_tunnel(port: int):
    cf = find_cloudflared()
    if not cf:
        print("[!] cloudflared tidak ditemukan. install: pkg install cloudflared / apt install cloudflared")
        return
    def _run():
        try:
            proc = subprocess.Popen(
                [cf, "tunnel", "--url", f"http://127.0.0.1:{port}", "--no-autoupdate"],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1
            )
            url_re = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")
            for line in proc.stdout:
                m = url_re.search(line)
                if m and not PUBLIC_URL["url"]:
                    PUBLIC_URL["url"] = m.group(0)
                    print(f"\n[+] PUBLIC URL: {PUBLIC_URL['url']}\n")
        except Exception as e:
            print(f"[!] tunnel error: {e}")
    threading.Thread(target=_run, daemon=True).start()

# ─────────────────────────────────────────────────────────────
# FLASK APP
# ─────────────────────────────────────────────────────────────
app = Flask(__name__)
STATE = {"reporter": None}

def page_html() -> str:
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HOZOO MD — TikTok Live Reporter</title>
<style>
  :root {{
    --bg:#0b0b0f; --panel:#12121a; --panel2:#1a1a24; --line:#232334;
    --fg:#e8e8f0; --dim:#8a8aa0; --accent:#ff2d55; --ok:#22c55e; --bad:#ef4444;
  }}
  * {{ box-sizing:border-box; }}
  body {{
    margin:0; background:radial-gradient(1200px 600px at 50% -10%, #1a0010 0%, var(--bg) 60%);
    color:var(--fg); font-family:'Segoe UI',system-ui,sans-serif; min-height:100vh;
  }}
  header {{
    background:linear-gradient(180deg, rgba(255,45,85,.12), transparent),
               url('{HEADER_IMG}') center/cover no-repeat;
    padding:38px 20px; text-align:center; border-bottom:1px solid var(--line);
    position:relative;
  }}
  header::after {{ content:""; position:absolute; inset:0; background:rgba(0,0,0,.55); }}
  header > * {{ position:relative; z-index:1; }}
  h1 {{
    margin:0; font-size:30px; letter-spacing:2px; font-weight:800;
    background:linear-gradient(90deg,#ff2d55,#ff8a3d); -webkit-background-clip:text; color:transparent;
  }}
  .sub {{ color:var(--dim); font-size:13px; margin-top:6px; letter-spacing:3px; }}
  .wrap {{ max-width:900px; margin:0 auto; padding:24px 16px 60px; }}
  .card {{
    background:var(--panel); border:1px solid var(--line); border-radius:14px;
    padding:20px; margin-bottom:18px; box-shadow:0 8px 30px rgba(0,0,0,.4);
  }}
  .menu-img {{ width:100%; border-radius:10px; border:1px solid var(--line); margin-bottom:16px; display:block; }}
  label {{ display:block; font-size:12px; color:var(--dim); letter-spacing:1px; margin-bottom:6px; text-transform:uppercase; }}
  input[type=text] {{
    width:100%; padding:13px 14px; background:var(--panel2); color:var(--fg);
    border:1px solid var(--line); border-radius:10px; font-size:14px; outline:none;
  }}
  input[type=text]:focus {{ border-color:var(--accent); }}
  .row {{ display:flex; gap:10px; margin-top:14px; flex-wrap:wrap; }}
  button {{
    flex:1; min-width:140px; padding:13px 16px; border-radius:10px; border:none;
    font-weight:700; letter-spacing:1px; cursor:pointer; font-size:14px; transition:.15s;
  }}
  .btn-start {{ background:linear-gradient(90deg,#ff2d55,#ff6a3d); color:#fff; }}
  .btn-start:hover {{ filter:brightness(1.12); }}
  .btn-stop  {{ background:var(--panel2); color:var(--fg); border:1px solid var(--line); }}
  .btn-stop:hover {{ border-color:var(--bad); color:var(--bad); }}
  .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(110px,1fr)); gap:10px; margin-top:16px; }}
  .stat {{ background:var(--panel2); border:1px solid var(--line); border-radius:10px; padding:12px; text-align:center; }}
  .stat .k {{ font-size:11px; color:var(--dim); letter-spacing:1px; text-transform:uppercase; }}
  .stat .v {{ font-size:22px; font-weight:800; margin-top:4px; }}
  .v.ok {{ color:var(--ok); }} .v.bad {{ color:var(--bad); }} .v.accent {{ color:var(--accent); }}
  .pill {{ display:inline-block; padding:4px 12px; border-radius:99px; font-size:12px; font-weight:700; letter-spacing:1px; }}
  .pill.on  {{ background:rgba(34,197,94,.15); color:var(--ok); border:1px solid rgba(34,197,94,.4); }}
  .pill.off {{ background:rgba(138,138,160,.12); color:var(--dim); border:1px solid var(--line); }}
  .public {{
    margin-top:10px; background:var(--panel2); border:1px dashed var(--line);
    border-radius:10px; padding:12px; font-family:monospace; font-size:13px;
    color:var(--dim); word-break:break-all;
  }}
  .public a {{ color:#ff8a3d; text-decoration:none; }}
  .log {{
    background:#07070b; border:1px solid var(--line); border-radius:10px;
    padding:12px; height:220px; overflow-y:auto; font-family:monospace; font-size:12px;
    color:#b8b8cc; white-space:pre-wrap; line-height:1.5;
  }}
  .log::-webkit-scrollbar {{ width:8px; }}
  .log::-webkit-scrollbar-thumb {{ background:var(--line); border-radius:4px; }}
  .footer {{ text-align:center; color:var(--dim); font-size:11px; letter-spacing:2px; margin-top:30px; }}
</style>
</head>
<body>
  <header>
    <h1>HOZOO MD</h1>
    <div class="sub">TIKTOK LIVE REPORTER — MULTI ACCOUNT</div>
  </header>
  <div class="wrap">
    <div class="card">
      <img class="menu-img" src="{MENU_IMG}" alt="menu">
      <label>Live URL Target</label>
      <input type="text" id="url" placeholder="https://www.tiktok.com/@username/live">
      <div class="row">
        <button class="btn-start" onclick="startReporter()">▶ START REPORT</button>
        <button class="btn-stop" onclick="stopReporter()">■ STOP</button>
      </div>
      <div class="stats">
        <div class="stat"><div class="k">Status</div><div class="v" id="s-status"><span class="pill off">IDLE</span></div></div>
        <div class="stat"><div class="k">Akun</div><div class="v accent" id="s-acc">0</div></div>
        <div class="stat"><div class="k">Total</div><div class="v accent" id="s-total">0</div></div>
        <div class="stat"><div class="k">Sukses</div><div class="v ok" id="s-ok">0</div></div>
        <div class="stat"><div class="k">Gagal</div><div class="v bad" id="s-fail">0</div></div>
      </div>
      <div class="public" id="public">public link: <span id="purl">waiting cloudflared...</span></div>
    </div>
    <div class="card">
      <label>Live Log</label>
      <div class="log" id="log"></div>
    </div>
    <div class="footer">HOZOO MD • DGXEONHOZOOMD • MULTI-COOKIE ROTATOR</div>
  </div>

<script>
async function startReporter() {{
  const url = document.getElementById('url').value.trim();
  if (!url) return alert('URL kosong');
  const r = await fetch('/api/start', {{
    method:'POST', headers:{{'Content-Type':'application/json'}},
    body: JSON.stringify({{url}})
  }});
  const j = await r.json();
  if (!j.ok) alert(j.error || 'gagal start');
  poll();
}}
async function stopReporter() {{
  await fetch('/api/stop', {{method:'POST'}});
  poll();
}}
async function poll() {{
  try {{
    const r = await fetch('/api/stats');
    const j = await r.json();
    const st = document.getElementById('s-status');
    st.innerHTML = j.running
      ? '<span class="pill on">RUNNING</span>'
      : '<span class="pill off">IDLE</span>';
    document.getElementById('s-acc').textContent = j.accounts || 0;
    document.getElementById('s-total').textContent = j.total;
    document.getElementById('s-ok').textContent = j.ok;
    document.getElementById('s-fail').textContent = j.fail;
    const lr = await fetch('/api/log');
    const lj = await lr.json();
    const box = document.getElementById('log');
    box.textContent = lj.lines.join('\\n');
    box.scrollTop = box.scrollHeight;
    const pr = await fetch('/api/public');
    const pj = await pr.json();
    const purl = document.getElementById('purl');
    if (pj.url) purl.innerHTML = '<a href="'+pj.url+'" target="_blank">'+pj.url+'</a>';
  }} catch(e) {{}}
}}
setInterval(poll, 2000); poll();
</script>
</body>
</html>"""

@app.route("/")
def index():
    return Response(page_html(), mimetype="text/html")

@app.route("/api/start", methods=["POST"])
def api_start():
    data = request.get_json(force=True, silent=True) or {}
    url = (data.get("url") or "").strip()
    if not url:
        return jsonify({"ok": False, "error": "url kosong"})
    if "tiktok.com" not in url or "/live" not in url:
        return jsonify({"ok": False, "error": "url harus link live tiktok valid"})
    if STATE["reporter"] and STATE["reporter"].running:
        return jsonify({"ok": False, "error": "reporter masih jalan, stop dulu"})
    rep = TikTokLiveReporter(COOKIE_POOL, url, threads=MAX_THREADS)
    if not rep.start():
        return jsonify({"ok": False, "error": "gagal start — cek log / akun live / cookie expired"})
    STATE["reporter"] = rep
    return jsonify({"ok": True})

@app.route("/api/stop", methods=["POST"])
def api_stop():
    if STATE["reporter"]:
        STATE["reporter"].stop()
    return jsonify({"ok": True})

@app.route("/api/stats")
def api_stats():
    rep = STATE["reporter"]
    if not rep:
        return jsonify({"running": False, "total": 0, "ok": 0, "fail": 0, "accounts": 0})
    return jsonify(rep.stats())

@app.route("/api/log")
def api_log():
    rep = STATE["reporter"]
    if not rep:
        return jsonify({"lines": ["menunggu start..."]})
    return jsonify({"lines": rep.tail(80)})

@app.route("/api/public")
def api_public():
    return jsonify({"url": PUBLIC_URL["url"]})

# ─────────────────────────────────────────────────────────────
# BOOT
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    PORT = int(os.environ.get("PORT", "5000"))
    print(r"""
    ╔═══════════════════════════════════════╗
    ║  HOZOO MD — TIKTOK LIVE REPORTER       ║
    ║  Multi-Cookie Pool + Cloudflared       ║
    ╚═══════════════════════════════════════╝
    """)
    print(f"[*] local:  http://127.0.0.1:{PORT}")
    print(f"[*] cookie pool: {len(COOKIE_POOL)} akun")
    start_tunnel(PORT)
    app.run(host="0.0.0.0", port=PORT, threaded=True, use_reloader=False)
