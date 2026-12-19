# فرهنگ داده و روابط

هر جدول یک id از نوع UUID و created_at از نوع timestamptz دارد. علامت ? یعنی اختیاری. ارجاع‌های خارجی با پسوند ref از سرویس مرجع دریافت می‌شوند.

## اقامتگاه · property

| ستون | نوع | مرجع |
|---|---|---|
| org_ref | text | — |
| title | text | — |
| zone | text | — |



## واحداقامتی · unit

| ستون | نوع | مرجع |
|---|---|---|
| property_id | uuid | property |
| code | text | — |
| capacity | integer | — |

`unique(property_id,code)` `check(capacity>0)`

## درخواست‌تنظیم · config

| ستون | نوع | مرجع |
|---|---|---|
| org_ref | text | — |
| kind | text | — |
| base_id | uuid ? | policy |
| state | text | — |



## محدوده · scope

| ستون | نوع | مرجع |
|---|---|---|
| config_id | uuid | config |
| org_unit_ref | text | — |
| unit_id | uuid ? | unit |



## گروه · audience

| ستون | نوع | مرجع |
|---|---|---|
| org_ref | text | — |
| group_ref | text | — |
| authority | text | — |



## احراز · eligibility

| ستون | نوع | مرجع |
|---|---|---|
| audience_id | uuid | audience |
| person_ref | text | — |
| agent_ref | text ? | — |
| scope_id | uuid | scope |
| valid_until | timestamptz ? | — |
| person_evidence | text | — |
| agent_evidence | text ? | — |
| result | text | — |



## تخصیص‌نقش · role_grant

| ستون | نوع | مرجع |
|---|---|---|
| account_ref | text | — |
| role_ref | text | — |
| scope_id | uuid | scope |
| starts | timestamptz | — |
| ends | timestamptz ? | — |
| previous_id | uuid ? | role_grant |
| state | text | — |

`check(ends>starts)`

## نسخه‌سیاست · policy

| ستون | نوع | مرجع |
|---|---|---|
| config_id | uuid | config |
| revision | integer | — |
| starts | timestamptz | — |
| ends | timestamptz ? | — |
| publish_vote | boolean | — |
| booking_vote | boolean | — |
| hold_seconds | integer ? | — |
| rules | jsonb | — |
| state | text | — |

`unique(config_id,revision)` `check(ends>starts)`

## سهمیه · quota

| ستون | نوع | مرجع |
|---|---|---|
| policy_id | uuid | policy |
| scope_id | uuid | scope |
| audience_id | uuid | audience |
| priority | integer | — |
| ceiling | integer | — |
| limit_count | integer | — |
| period | text | — |
| incompatible_roles | jsonb | — |



## قاعده‌تأیید · approval_rule

| ستون | نوع | مرجع |
|---|---|---|
| policy_id | uuid | policy |
| stage | text | — |
| scope_id | uuid | scope |
| authority | text | — |
| alternate | text ? | — |
| timeout_seconds | integer | — |
| escalation | text | — |



## عرضه · listing

| ستون | نوع | مرجع |
|---|---|---|
| property_id | uuid | property |



## واحدهای‌آگهی · listing_unit

| ستون | نوع | مرجع |
|---|---|---|
| listing_id | uuid | listing |
| unit_id | uuid | unit |

`unique(listing_id,unit_id) `

## نسخه‌عرضه · offer

| ستون | نوع | مرجع |
|---|---|---|
| listing_id | uuid | listing |
| policy_id | uuid | policy |
| revision | integer | — |
| capacity | integer | — |
| included | integer | — |
| extra_fee | numeric(20,4) | — |
| mode | text | — |
| state | text | — |

`check(included between 1 and capacity and extra_fee>=0)` `check(mode in ('instant','approval'))` `unique(listing_id,revision)` `check(capacity>0)`

## مخاطب · allowed

| ستون | نوع | مرجع |
|---|---|---|
| offer_id | uuid | offer |
| audience_id | uuid | audience |

`unique(offer_id,audience_id)`

## نرخ‌شب · rate

| ستون | نوع | مرجع |
|---|---|---|
| offer_id | uuid | offer |
| night | date | — |
| amount | numeric(20,4) | — |
| currency | text | — |

`unique(offer_id,night)` `check(amount>=0)`

## رزرو · booking

| ستون | نوع | مرجع |
|---|---|---|
| org_ref | text | — |
| state | text | — |



## درخواست · operation

| ستون | نوع | مرجع |
|---|---|---|
| booking_id | uuid | booking |
| kind | text | — |
| applicant_ref | text | — |
| agent_ref | text ? | — |
| guest_ref | text | — |
| request_key | text | — |
| state | text | — |
| base_id | uuid ? | revision |
| resume_step | text ? | — |

`unique(request_key)`

## نسخه‌درخواست · request_version

| ستون | نوع | مرجع |
|---|---|---|
| operation_id | uuid | operation |
| seq | integer | — |
| offer_id | uuid | offer |
| unit_id | uuid | unit |
| eligibility_id | uuid ? | eligibility |
| arrival | date | — |
| departure | date | — |
| guests | integer | — |

`unique(operation_id,seq)` `check(departure>arrival and guests>0)`

## قیمت · quote

| ستون | نوع | مرجع |
|---|---|---|
| request_version_id | uuid | request_version |
| amount | numeric(20,4) | — |
| currency | text | — |
| terms | jsonb | — |
| accepted_by | text ? | — |
| accepted_at | timestamptz ? | — |

`check(amount>=0)`

## نگهداری · hold

| ستون | نوع | مرجع |
|---|---|---|
| quote_id | uuid ? | quote |
| request_version_id | uuid | request_version |
| unit_id | uuid | unit |
| expires | timestamptz | — |
| state | text | — |
| released_at | timestamptz ? | — |



## نسخه‌رزرو · revision

| ستون | نوع | مرجع |
|---|---|---|
| operation_id | uuid | operation |
| booking_id | uuid | booking |
| seq | integer | — |
| request_version_id | uuid | request_version |
| quote_id | uuid ? | quote |
| active | boolean | — |
| result | text | — |

`unique(booking_id,seq)`

## تخصیص‌شب · allocation

| ستون | نوع | مرجع |
|---|---|---|
| unit_id | uuid | unit |
| night | date | — |
| hold_id | uuid ? | hold |
| revision_id | uuid ? | revision |
| released_at | timestamptz ? | — |

`check(num_nonnulls(hold_id,revision_id)=1)`

## مصرف‌سهمیه · quota_use

| ستون | نوع | مرجع |
|---|---|---|
| quota_id | uuid | quota |
| request_version_id | uuid | request_version |
| beneficiary_ref | text | — |
| period | text | — |
| quantity | integer | — |
| state | text | — |

`unique(quota_id,request_version_id,beneficiary_ref,period)`

## رأی · vote

| ستون | نوع | مرجع |
|---|---|---|
| approval_rule_id | uuid ? | approval_rule |
| policy_id | uuid ? | policy |
| offer_id | uuid ? | offer |
| request_version_id | uuid ? | request_version |
| flow_ref | text | — |
| stage | text | — |
| actor_ref | text ? | — |
| due | timestamptz ? | — |
| result | text ? | — |
| reason | text ? | — |
| decided_at | timestamptz ? | — |

`check(num_nonnulls(policy_id,offer_id,request_version_id)=1)`

## تغییرعرضه · change_log

| ستون | نوع | مرجع |
|---|---|---|
| offer_id | uuid | offer |
| starts | date | — |
| ends | date | — |
| kind | text | — |
| result | text | — |



## تعارض · conflict

| ستون | نوع | مرجع |
|---|---|---|
| change_log_id | uuid | change_log |
| revision_id | uuid | revision |
| reason | text | — |



## اقامت · stay

| ستون | نوع | مرجع |
|---|---|---|
| booking_id | uuid | booking |
| unit_id | uuid | unit |
| state | text | — |
| expected | timestamptz | — |
| entered | timestamptz ? | — |
| exited | timestamptz ? | — |

`unique(booking_id)` `check(exited>=entered)`

## نظافت · cleaning

| ستون | نوع | مرجع |
|---|---|---|
| stay_id | uuid | stay |
| unit_id | uuid | unit |
| assignee_ref | text | — |
| due | timestamptz | — |
| result | text ? | — |
| readiness | text ? | — |



## اختلال · incident

| ستون | نوع | مرجع |
|---|---|---|
| property_id | uuid | property |
| state | text | — |



## نسخه‌رخداد · incident_version

| ستون | نوع | مرجع |
|---|---|---|
| incident_id | uuid | incident |
| seq | integer | — |
| severity | text | — |
| reason | text | — |
| effective | timestamptz | — |
| evidence | jsonb | — |

`unique(incident_id,seq)`

## دامنه · impact

| ستون | نوع | مرجع |
|---|---|---|
| incident_version_id | uuid | incident_version |
| unit_id | uuid | unit |
| night | date | — |

`unique(incident_version_id,unit_id,night)`

## مانع · block

| ستون | نوع | مرجع |
|---|---|---|
| unit_id | uuid | unit |
| night | date | — |
| impact_id | uuid ? | impact |
| cleaning_id | uuid ? | cleaning |
| result | text | — |
| readiness | text ? | — |
| cleared_at | timestamptz ? | — |

`check(num_nonnulls(impact_id,cleaning_id)=1)`

## مورد‌متأثر · affected

| ستون | نوع | مرجع |
|---|---|---|
| incident_id | uuid | incident |
| booking_id | uuid | booking |
| revision_id | uuid | revision |
| priority | integer | — |
| entry_state | text | — |
| outcome | text ? | — |
| financial_state | text | — |
| exit_reason | text ? | — |

`unique(incident_id,booking_id)`

## تماس · contact

| ستون | نوع | مرجع |
|---|---|---|
| affected_id | uuid | affected |
| recipient_ref | text | — |
| assignee_ref | text | — |
| due | timestamptz | — |
| next_notice | timestamptz ? | — |
| evidence | text ? | — |
| state | text | — |



## پیشنهاد · proposal

| ستون | نوع | مرجع |
|---|---|---|
| affected_id | uuid | affected |
| request_version_id | uuid | request_version |
| seq | integer | — |
| hold_id | uuid | hold |
| estimate | numeric(20,4) | — |
| currency | text | — |
| deadline | timestamptz | — |
| response | text ? | — |
| responder_ref | text ? | — |
| answered_at | timestamptz ? | — |

`unique(affected_id,seq)`

## تصمیم‌اسکان · resolution

| ستون | نوع | مرجع |
|---|---|---|
| affected_id | uuid | affected |
| proposal_id | uuid ? | proposal |
| operation_id | uuid ? | operation |
| authority | text | — |
| decision | text | — |
| reason | text | — |
| handover_plan | text ? | — |
| consent_ref | text ? | — |



## تعهد · obligation

| ستون | نوع | مرجع |
|---|---|---|
| operation_id | uuid | operation |
| original_id | uuid ? | obligation |
| kind | text | — |
| amount | numeric(20,4) | — |
| currency | text | — |
| method | text | — |
| state | text | — |

`check(amount>0)` `check(original_id<>id)`

## پاسخ‌مالی · receipt

| ستون | نوع | مرجع |
|---|---|---|
| obligation_id | uuid | obligation |
| provider | text | — |
| external_ref | text | — |
| payload | jsonb | — |
| amount | numeric(20,4) | — |
| currency | text | — |
| received | timestamptz | — |

`unique(provider,external_ref)`

## تطبیق · reconciliation

| ستون | نوع | مرجع |
|---|---|---|
| receipt_id | uuid | receipt |
| result | text | — |
| final | boolean | — |
| evidence | text | — |
| reason | text ? | — |



## اثرمالی · effect

| ستون | نوع | مرجع |
|---|---|---|
| obligation_id | uuid | obligation |
| reconciliation_id | uuid | reconciliation |
| effect_key | text | — |
| kind | text | — |
| amount | numeric(20,4) | — |

`unique(effect_key)`

## پرونده · ticket

| ستون | نوع | مرجع |
|---|---|---|
| org_ref | text | — |
| problem_key | text | — |
| booking_id | uuid ? | booking |
| operation_id | uuid ? | operation |
| incident_id | uuid ? | incident |
| affected_id | uuid ? | affected |
| stay_id | uuid ? | stay |
| obligation_id | uuid ? | obligation |
| category | text | — |
| priority | integer | — |
| state | text | — |
| source | text | — |
| result | text ? | — |
| reason | text ? | — |
| closed_at | timestamptz ? | — |



## گزارش · report

| ستون | نوع | مرجع |
|---|---|---|
| ticket_id | uuid | ticket |
| reporter_ref | text | — |
| description | text | — |
| reported | timestamptz | — |
| evidence | text ? | — |
| source_key | text | — |

`unique(source_key)`

## اقدام · action

| ستون | نوع | مرجع |
|---|---|---|
| ticket_id | uuid | ticket |
| previous_ref | text ? | — |
| assignee_ref | text | — |
| due | timestamptz | — |
| kind | text | — |
| reason | text | — |
| response | text ? | — |
| responded_at | timestamptz ? | — |
| evidence | text ? | — |



## اعلان · notice

| ستون | نوع | مرجع |
|---|---|---|
| ticket_id | uuid ? | ticket |
| operation_id | uuid ? | operation |
| affected_id | uuid ? | affected |
| recipient_ref | text | — |
| origin | text | — |
| message_key | text | — |
| payload | jsonb | — |
| state | text | — |
| attempts | integer | — |

`unique(origin,message_key,recipient_ref)`

## سابقه · history

| ستون | نوع | مرجع |
|---|---|---|
| actor_ref | text | — |
| entity | text | — |
| entity_id | uuid | — |
| old_state | text ? | — |
| new_state | text | — |
| reason | text ? | — |
| correlation_ref | text | — |
| changes | jsonb | — |



## تقویم · night_calendar

| ستون | نوع | مرجع |
|---|---|---|
| unit_id | uuid | unit |
| night | date | — |
| rate_id | uuid ? | rate |
| state | text | — |

`unique(unit_id,night)`

## جابه‌جایی · transfer

| ستون | نوع | مرجع |
|---|---|---|
| stay_id | uuid | stay |
| unit_id | uuid | unit |
| starts | timestamptz | — |
| ends | timestamptz ? | — |
| consent_ref | text ? | — |
| resolution_id | uuid ? | resolution |



## پیگیری · followup

| ستون | نوع | مرجع |
|---|---|---|
| obligation_id | uuid | obligation |
| ticket_id | uuid | ticket |
| authority | text ? | — |
| mismatch | text | — |
| assignee_ref | text | — |
| due | timestamptz | — |
| evidence | text ? | — |
| state | text | — |



## نگهداری‌متأثر · hold_impact

| ستون | نوع | مرجع |
|---|---|---|
| incident_id | uuid | incident |
| hold_id | uuid | hold |
| result | text | — |

`unique(incident_id,hold_id)`

## ریزقیمت‌شب · quote_night

| ستون | نوع | مرجع |
|---|---|---|
| quote_id | uuid | quote |
| rate_id | uuid | rate |
| night | date | — |
| guests | integer | — |
| included | integer | — |
| capacity | integer | — |
| base | numeric(20,4) | — |
| extra_fee | numeric(20,4) | — |

`unique(quote_id,night)` `check(included between 1 and capacity and guests between 1 and capacity and base>=0 and extra_fee>=0)`

ستون محاسباتی total از نوع numeric(20,4) جمع نرخ پایه و هزینه نفرات اضافه همان شب است.

## مزایای سازمانی

| جدول | ستون‌ها و کاربرد |
|---|---|
| benefit_rule | quota_id سهمیه گروه در نسخه سیاست، currency ارز، discount_pct درصد تخفیف و subsidy_pct درصد حمایت از ۰ تا ۱۰۰، subsidy_cap سقف اختیاری هر قیمت. درصدها numeric(5,2) و سقف numeric(20,4) است. |
| benefit_split | quote_id قیمت یکتا، request_version_id نسخه درخواست، rule_id قاعده، quota_id سهمیه و usage_id نگهداری یا مصرف سهمیه از نوع UUID. currency ارز متنی، gross مبلغ عمومی، discount تخفیف، sponsor سهم سازمان و guest سهم مهمان از نوع numeric(20,4). |
| quote_summary | نمای خواندنی همه قیمت‌ها شامل quote_id، currency، gross، discount، sponsor و guest. برای قیمت عمومی دو کسر صفرند. |

## نمودار همه کلیدهای خارجی

```mermaid
erDiagram
quota ||--o| benefit_rule : defines
benefit_rule ||--o{ benefit_split : applies
quote ||--o| benefit_split : prices
quota_use ||--o{ benefit_split : tracks
property ||--o{ unit : property_id
policy |o--o{ config : base_id
config ||--o{ scope : config_id
unit |o--o{ scope : unit_id
audience ||--o{ eligibility : audience_id
scope ||--o{ eligibility : scope_id
scope ||--o{ role_grant : scope_id
role_grant |o--o{ role_grant : previous_id
config ||--o{ policy : config_id
policy ||--o{ quota : policy_id
scope ||--o{ quota : scope_id
audience ||--o{ quota : audience_id
policy ||--o{ approval_rule : policy_id
scope ||--o{ approval_rule : scope_id
property ||--o{ listing : property_id
listing ||--o{ listing_unit : listing_id
unit ||--o{ listing_unit : unit_id
listing ||--o{ offer : listing_id
policy ||--o{ offer : policy_id
offer ||--o{ allowed : offer_id
audience ||--o{ allowed : audience_id
offer ||--o{ rate : offer_id
booking ||--o{ operation : booking_id
revision |o--o{ operation : base_id
operation ||--o{ request_version : operation_id
offer ||--o{ request_version : offer_id
unit ||--o{ request_version : unit_id
eligibility |o--o{ request_version : eligibility_id
request_version ||--o{ quote : request_version_id
quote |o--o{ hold : quote_id
request_version ||--o{ hold : request_version_id
unit ||--o{ hold : unit_id
operation ||--o{ revision : operation_id
booking ||--o{ revision : booking_id
request_version ||--o{ revision : request_version_id
quote |o--o{ revision : quote_id
unit ||--o{ allocation : unit_id
hold |o--o{ allocation : hold_id
revision |o--o{ allocation : revision_id
quota ||--o{ quota_use : quota_id
request_version ||--o{ quota_use : request_version_id
approval_rule |o--o{ vote : approval_rule_id
policy |o--o{ vote : policy_id
offer |o--o{ vote : offer_id
request_version |o--o{ vote : request_version_id
offer ||--o{ change_log : offer_id
change_log ||--o{ conflict : change_log_id
revision ||--o{ conflict : revision_id
booking ||--o{ stay : booking_id
unit ||--o{ stay : unit_id
stay ||--o{ cleaning : stay_id
unit ||--o{ cleaning : unit_id
property ||--o{ incident : property_id
incident ||--o{ incident_version : incident_id
incident_version ||--o{ impact : incident_version_id
unit ||--o{ impact : unit_id
unit ||--o{ block : unit_id
impact |o--o{ block : impact_id
cleaning |o--o{ block : cleaning_id
incident ||--o{ affected : incident_id
booking ||--o{ affected : booking_id
revision ||--o{ affected : revision_id
affected ||--o{ contact : affected_id
affected ||--o{ proposal : affected_id
request_version ||--o{ proposal : request_version_id
hold ||--o{ proposal : hold_id
affected ||--o{ resolution : affected_id
proposal |o--o{ resolution : proposal_id
operation |o--o{ resolution : operation_id
operation ||--o{ obligation : operation_id
obligation |o--o{ obligation : original_id
obligation ||--o{ receipt : obligation_id
receipt ||--o{ reconciliation : receipt_id
obligation ||--o{ effect : obligation_id
reconciliation ||--o{ effect : reconciliation_id
booking |o--o{ ticket : booking_id
operation |o--o{ ticket : operation_id
incident |o--o{ ticket : incident_id
affected |o--o{ ticket : affected_id
stay |o--o{ ticket : stay_id
obligation |o--o{ ticket : obligation_id
ticket ||--o{ report : ticket_id
ticket ||--o{ action : ticket_id
ticket |o--o{ notice : ticket_id
operation |o--o{ notice : operation_id
affected |o--o{ notice : affected_id
unit ||--o{ night_calendar : unit_id
rate |o--o{ night_calendar : rate_id
stay ||--o{ transfer : stay_id
unit ||--o{ transfer : unit_id
resolution |o--o{ transfer : resolution_id
obligation ||--o{ followup : obligation_id
ticket ||--o{ followup : ticket_id
incident ||--o{ hold_impact : incident_id
hold ||--o{ hold_impact : hold_id
quote ||--o{ quote_night : quote_id
rate ||--o{ quote_night : rate_id
```

