# 指标字典模板使用说明

请每行记录一个看板指标/曲线。不要只写业务简称。`iotdb_path_or_source_field` 是历史列名，泛指"确切的数据来源定位"——IoTDB 路径 / InfluxDB measurement+field / TDengine 表名+列 / TimescaleDB 表名+列 / 业务 API 字段，必须由数据负责人确认。缺信息写"待确认"，不要猜。

字段说明：
- metric_id：稳定、唯一的英文/数字标识。
- display_name：业务人员看见的名称。
- source_model：数据源与方言，如 IoTDB tree/table、InfluxDB 2.x Flux、TDengine 3.x、TimescaleDB、business_api。
- iotdb_path_or_source_field：确切路径 / 表名+列名 / measurement+field / 接口字段（列名沿用历史模板，按实际数据源填写）。
- device_scope：允许读取的设备范围。
- data_type / unit：类型和工程单位。
- business_meaning：现场含义，是否瞬时值/累计值。
- aggregation：原始值、avg、max、min、last 等，并解释选择理由。
- window / timezone：统计区间和显示时区。
- sample_interval / expected_delay：采样周期和允许延迟。
- missing_value_rule：空值、断线、零值的区分规则。
- threshold_rule：阈值和责任人；没有就填待确认。
- access_classification：普通/内部/敏感/待确认。
- owner / verified_on：数据负责人和最近核对日期。

CSV 列头位于同目录 metric-dictionary.csv。
