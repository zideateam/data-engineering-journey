# Week 04 Assignment Notes

## 1. কতদূর পর্যন্ত করেছি

আমি Level 3 পর্যন্ত সম্পন্ন করেছি। Level 1-এ item report, Level 2-এ clean CSV, এবং Level 3-এ JSON report তৈরি ও যাচাই করেছি।

## 2. কোথায় আটকেছিলাম এবং কীভাবে বের হলাম

week-04 ফোল্ডারে কোড কপি করে চালানোর সময় FileNotFoundError হচ্ছিল, কারণ raw data file-এর path শুধু assignment folder-এর জন্য লেখা ছিল। পরে script-এর location থেকে raw data file-এর জন্য সঠিক relative/absolute path নির্ধারণ করেছি, তাই একই code week-04 folder থেকেও চলেছে।

## 3. CSV এবং JSON-এর পার্থক্য

CSV হলো row এবং column-ভিত্তিক tabular data format; এটি সহজে spreadsheet-এ খোলা যায়, কিন্তু nested data এবং data type information ধরে রাখে না।
JSON key-value এবং nested object/array support করে; তাই complex report এবং number/string type বজায় রেখে data exchange করার জন্য বেশি উপযোগী।
