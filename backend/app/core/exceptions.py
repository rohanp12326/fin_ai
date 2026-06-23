from fastapi import HTTPException, status


class FinAIException(HTTPException):
    """Base exception for FinAI Guard."""
    pass


class InvalidCSVException(FinAIException):
    def __init__(self, detail: str = "Invalid CSV file. Please upload a valid .csv file."):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class FileTooLargeException(FinAIException):
    def __init__(self, max_mb: int = 20):
        super().__init__(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds limit of {max_mb} MB.",
        )


class DatasetNotFound(FinAIException):
    def __init__(self, dataset_id: str = ""):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset not found: {dataset_id}",
        )


class ModelRunNotFound(FinAIException):
    def __init__(self, model_run_id: str = ""):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Model run not found: {model_run_id}",
        )


class TargetColumnNotFound(FinAIException):
    def __init__(self, column: str = ""):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Target column '{column}' not found in dataset.",
        )


class ModelTrainingError(FinAIException):
    def __init__(self, reason: str = ""):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model training failed: {reason}",
        )


class InsufficientDataError(FinAIException):
    def __init__(self, detail: str = "Dataset does not meet minimum requirements."):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class ReportNotFound(FinAIException):
    def __init__(self, report_id: str = ""):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Report not found: {report_id}",
        )


class RiskAssessmentNotFound(FinAIException):
    def __init__(self, model_run_id: str = ""):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Risk assessment not found. Run evaluation first.",
        )

