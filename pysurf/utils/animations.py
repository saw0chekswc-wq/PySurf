"""
Animation utilities for PySurf browser
Provides smooth transitions and visual effects using Qt's animation framework
"""
from PyQt5.QtCore import QPropertyAnimation, QEasingCurve, QParallelAnimationGroup, QPoint
from PyQt5.QtWidgets import QWidget, QGraphicsOpacityEffect


class AnimationHelper:
    """Helper class for creating smooth animations"""
    
    @staticmethod
    def fade_widget(widget: QWidget, duration: int = 150,
                    start_opacity: float = 0.0, end_opacity: float = 1.0):
        """
        Fade in/out animation for widgets
        
        Args:
            widget: The widget to animate
            duration: Animation duration in milliseconds
            start_opacity: Starting opacity (0.0 to 1.0)
            end_opacity: Ending opacity (0.0 to 1.0)
            
        Returns:
            QPropertyAnimation: The animation object
        """
        effect = QGraphicsOpacityEffect(widget)
        widget.setGraphicsEffect(effect)
        
        animation = QPropertyAnimation(effect, b"opacity")
        animation.setDuration(duration)
        animation.setStartValue(start_opacity)
        animation.setEndValue(end_opacity)
        animation.setEasingCurve(QEasingCurve.InOutQuad)
        animation.start()
        
        return animation
    
    @staticmethod
    def slide_widget(widget: QWidget, direction: str = "down",
                     duration: int = 200, distance: int = 50):
        """
        Slide animation for dialogs/menus
        
        Args:
            widget: The widget to animate
            direction: Direction to slide ("up", "down", "left", "right")
            duration: Animation duration in milliseconds
            distance: Distance to slide in pixels
            
        Returns:
            QPropertyAnimation: The animation object
        """
        animation = QPropertyAnimation(widget, b"pos")
        animation.setDuration(duration)
        animation.setEasingCurve(QEasingCurve.OutCubic)
        
        current_pos = widget.pos()
        
        # Calculate start position based on direction
        if direction == "down":
            start_pos = QPoint(current_pos.x(), current_pos.y() - distance)
        elif direction == "up":
            start_pos = QPoint(current_pos.x(), current_pos.y() + distance)
        elif direction == "left":
            start_pos = QPoint(current_pos.x() + distance, current_pos.y())
        elif direction == "right":
            start_pos = QPoint(current_pos.x() - distance, current_pos.y())
        else:
            start_pos = current_pos
        
        animation.setStartValue(start_pos)
        animation.setEndValue(current_pos)
        animation.start()
        
        return animation
    
    @staticmethod
    def fade_and_slide(widget: QWidget, direction: str = "down",
                       duration: int = 200, distance: int = 50):
        """
        Combined fade and slide animation
        
        Args:
            widget: The widget to animate
            direction: Direction to slide
            duration: Animation duration in milliseconds
            distance: Distance to slide in pixels
            
        Returns:
            QParallelAnimationGroup: The animation group
        """
        animation_group = QParallelAnimationGroup()
        
        # Fade animation
        fade = AnimationHelper.fade_widget(widget, duration, 0.0, 1.0)
        
        # Slide animation
        slide = AnimationHelper.slide_widget(widget, direction, duration, distance)
        
        animation_group.addAnimation(fade)
        animation_group.addAnimation(slide)
        animation_group.start()
        
        return animation_group
    
    @staticmethod
    def smooth_scroll(widget: QWidget, target_value: int, duration: int = 300):
        """
        Smooth scroll animation for scroll areas
        
        Args:
            widget: The widget with a scroll bar
            target_value: Target scroll position
            duration: Animation duration in milliseconds
            
        Returns:
            QPropertyAnimation: The animation object
        """
        if hasattr(widget, 'verticalScrollBar'):
            scrollbar = widget.verticalScrollBar()
            animation = QPropertyAnimation(scrollbar, b"value")
            animation.setDuration(duration)
            animation.setStartValue(scrollbar.value())
            animation.setEndValue(target_value)
            animation.setEasingCurve(QEasingCurve.InOutQuad)
            animation.start()
            return animation
        return None
