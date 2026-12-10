# %%
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
df = pd.read_csv('2019-Oct.csv', nrows = 1000000)
df['event_time'] = pd.to_datetime(df['event_time'])

# выделение часа
df['event_hour'] = df['event_time'].dt.floor('h')

# певая когорта по часу
first_hour = df.groupby('user_id')['event_hour'].min().reset_index()
first_hour.columns = ['user_id', 'cohort_hour']
df = df.merge(first_hour, on= 'user_id', how = 'left')

# сколько часов прошло с первого события
df['cohort_index'] = ((df['event_hour'] - df['cohort_hour']).dt.total_seconds() / 3600).astype(int)

# retention по когорте и часу

# 1) размер когорты (сколько человек было в сети)
cohort_size = df.groupby('cohort_hour')['user_id'].nunique().reset_index()
cohort_size.columns = ['cohort_hour', 'cohort_size']

# 2) число уникальных пользователей
retention = df.groupby(['cohort_hour', 'cohort_index'])['user_id'].nunique().reset_index()
retention.columns = ['cohort_hour', 'cohort_index', 'users']
retention = retention.merge(cohort_size, on='cohort_hour', how='left')

# 3) retation rate
retention['retention_rate'] = (retention['users'] / retention['cohort_size'] * 100).round(1)

# матрица
matrix = retention.pivot(
    index='cohort_hour', 
    columns= 'cohort_index',
    values='retention_rate'
)
#matrix = matrix.iloc[:, 1:]


# визуал
plt.figure(figsize=(12, 8))
sns.heatmap(
    matrix,
    annot=True,
    fmt='.1f',
    cmap='YlOrRd',
    cbar_kws={'label': 'Retention, %'}
)
plt.title('Cohort Retention по часам (2019-10-01)')
plt.xlabel('Часов с первого события')
plt.ylabel('Когорта (час первого события)')
plt.tight_layout()
#plt.savefig('cohort_heatmap_hourly.png', dpi=150)
plt.show()

#retention.to_csv('retention.csv')
# %%
