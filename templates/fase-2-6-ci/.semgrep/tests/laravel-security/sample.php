<?php

use Illuminate\Support\Facades\DB;

function laravelSamples(string $column, string $rawHtml, string $payload)
{
    // ruleid: laravel-db-raw-var
    $expr = DB::raw($column);

    // ok: laravel-db-raw-var
    $safeExpr = DB::raw("COUNT(*) as total");

    // ruleid: php-unsafe-unserialize
    $badObj = unserialize($payload);

    // ok: php-unsafe-unserialize
    $safeObj = unserialize($payload, ["allowed_classes" => false]);

    // ruleid: laravel-blade-unescaped-output
    echo "{!! $rawHtml !!}";

    // ok: laravel-blade-unescaped-output
    echo "{{ $rawHtml }}";

    return [$expr, $safeExpr, $badObj, $safeObj];
}
