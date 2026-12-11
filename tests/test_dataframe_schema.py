import pandas as pd
import pytest

from operations_efficiency_dashboard import validate_data, generate_data


@pytest.mark.parametrize('column', ['Date', 'Machine', 'Operations', 'DelayedOperations', 'DelayMinutes'])
def test_duplicate_dataframe_columns_get_a_clear_error(column):
    frame = generate_data(days=1)
    frame = pd.concat([frame, frame[[column]]], axis=1)
    original = frame.copy(deep=True)
    with pytest.raises(ValueError, match='duplicate column'):
        validate_data(frame)
    pd.testing.assert_frame_equal(frame, original)
