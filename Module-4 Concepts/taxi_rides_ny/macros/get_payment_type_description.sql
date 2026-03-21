{% macro get_payment_type_description(payment_type_cd) -%}
    case cast({{ payment_type_cd }} as integer)
        when 1 then 'Credit Card'
        when 2 then 'Cash'
        when 3 then 'No charge'
        when 4 then 'Dispute'
        when 5 then 'Unknown'
        when 6 then 'Voided trip'
        else 'EMPTY'
    end

{%- endmacro %}

