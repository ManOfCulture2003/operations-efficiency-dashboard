from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest

from operations_efficiency_dashboard import NUMERIC, validate_data


@pytest.mark.parametrize('column', NUMERIC)
@pytest.mark.parametrize('kind', ['native_duration', 'object_duration', 'python_duration', 'native_date', 'object_date', 'python_date'])
def test_temporal_counts_are_rejected_without_changing_input(column, kind):
    frame = pd.DataFrame([dict(Date='2026-01-01', Machine='Machine_A', Operations=100,
                               DelayedOperations=10, DelayMinutes=20)])
    count = int(frame.loc[0, column])
    choices = {
        'native_duration': pd.Series([np.timedelta64(count, 'ns')]),
        'object_duration': pd.Series([np.timedelta64(count, 'ns')], dtype=object),
        'python_duration': pd.Series([timedelta(seconds=1)], dtype=object),
        'native_date': pd.Series([np.datetime64('1970-01-01T00:00:00.000000010')]),
        'object_date': pd.Series([np.datetime64('2026-01-01')], dtype=object),
        'python_date': pd.Series([date(2026, 1, 1)], dtype=object),
    }
    frame[column] = choices[kind]
    original = frame.copy(deep=True)
    with pytest.raises(ValueError, match='date/time'):
        validate_data(frame)
    pd.testing.assert_frame_equal(frame, original)
